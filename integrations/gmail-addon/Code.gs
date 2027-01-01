/**
 * AV Rental RMA Tracker — Google Workspace Gmail Add-on (Zero-PII)
 *
 * - Reads the currently selected Gmail message when opened.
 * - Strips sender local-part & display name to sender_domain BEFORE sending to AV Rental.
 * - Offers pre-filled Unit SN, Supplier, RMA #, Carrier, Tracking #, Status & ETA.
 * - Subscribes the Gmail thread and runs a 5-minute time-driven trigger to post new replies
 *   to each thread's scoped CapGmailThreadSync URL (/api/v1/integrations/gmail/sync/{token}).
 */

const PROP_BASE_URL = 'AVRENTAL_BASE_URL';
const PROP_API_TOKEN = 'AVRENTAL_API_TOKEN';
const PROP_SUBS = 'AVRENTAL_SUBSCRIBED_THREADS';

function getConfig_() {
  const props = PropertiesService.getUserProperties();
  return {
    baseUrl: (props.getProperty(PROP_BASE_URL) || '').replace(/\/+$/, ''),
    apiToken: props.getProperty(PROP_API_TOKEN) || '',
  };
}

function getLocalSubs_() {
  const raw = PropertiesService.getUserProperties().getProperty(PROP_SUBS);
  if (!raw) return {};
  try {
    return JSON.parse(raw);
  } catch (e) {
    return {};
  }
}

function saveLocalSubs_(map) {
  PropertiesService.getUserProperties().setProperty(PROP_SUBS, JSON.stringify(map));
}

function extractDomain_(fromHeader) {
  const s = String(fromHeader || '').trim();
  const match = s.match(/<([^>]+)>/);
  const email = match ? match[1] : s;
  const at = email.lastIndexOf('@');
  if (at < 0) return '';
  return email.slice(at + 1).trim().toLowerCase().replace(/^www\./, '');
}

function scrubEmails_(text) {
  return String(text || '').replace(/[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}/g, '[redacted-email]');
}

function callAPI_(path, method, payload, overrideBaseUrl, skipAuth) {
  const cfg = getConfig_();
  const base = (overrideBaseUrl || cfg.baseUrl || '').replace(/\/+$/, '');
  if (!base) throw new Error('Set AV Rental Server URL in Add-on settings first.');
  const headers = { 'Content-Type': 'application/json' };
  if (!skipAuth && cfg.apiToken) {
    headers.Authorization = 'Bearer ' + cfg.apiToken;
  }
  const opts = {
    method: method || 'GET',
    headers: headers,
    muteHttpExceptions: true,
  };
  if (payload !== undefined && payload !== null) {
    opts.payload = JSON.stringify(payload);
  }
  const resp = UrlFetchApp.fetch(base + path, opts);
  const code = resp.getResponseCode();
  const body = resp.getContentText() || '{}';
  let json;
  try {
    json = JSON.parse(body);
  } catch (e) {
    throw new Error('HTTP ' + code + ' from AV Rental');
  }
  if (code < 200 || code >= 300) {
    throw new Error(json.error || 'HTTP ' + code);
  }
  return json;
}

function onHomepage() {
  const cfg = getConfig_();
  const subs = getLocalSubs_();
  const subCount = Object.keys(subs).length;

  const section = CardService.newCardSection()
    .setHeader('Connection Settings (Zero-PII)')
    .addWidget(CardService.newTextInput()
      .setFieldName('base_url')
      .setTitle('AV Rental Server URL')
      .setValue(cfg.baseUrl || 'https://rental-erp.zalfie.com'))
    .addWidget(CardService.newTextInput()
      .setFieldName('api_token')
      .setTitle('API Bearer Token')
      .setHint('Workshop / Warehouse / Admin token from AV Rental')
      .setValue(cfg.apiToken ? '********' : ''))
    .addWidget(CardService.newTextButton()
      .setText('Save Settings & Enable 5-min Sync')
      .setTextButtonStyle(CardService.TextButtonStyle.FILLED)
      .setOnClickAction(CardService.newAction().setFunctionName('saveSettings')));

  const statusSec = CardService.newCardSection()
    .setHeader('Subscribed RMA Threads')
    .addWidget(CardService.newTextParagraph()
      .setText('Active local subscriptions: <b>' + subCount + '</b>. Only sender domain and scrubbed text are sent to AV Rental.'))
    .addWidget(CardService.newTextButton()
      .setText('Sync All Threads Now')
      .setOnClickAction(CardService.newAction().setFunctionName('manualSyncAll')));

  return CardService.newCardBuilder()
    .setHeader(CardService.newCardHeader().setTitle('AV Rental RMA Tracker'))
    .addSection(section)
    .addSection(statusSec)
    .build();
}

function saveSettings(e) {
  const props = PropertiesService.getUserProperties();
  const url = String(e.formInput.base_url || '').trim().replace(/\/+$/, '');
  const tok = String(e.formInput.api_token || '').trim();
  if (url) props.setProperty(PROP_BASE_URL, url);
  if (tok && tok !== '********') props.setProperty(PROP_API_TOKEN, tok);
  ensureSyncTrigger_();
  return CardService.newActionResponseBuilder()
    .setNotification(CardService.newNotification().setText('Settings saved. 5-minute sync trigger active.'))
    .setNavigation(CardService.newNavigation().updateCard(onHomepage()))
    .build();
}

function onGmailMessageOpen(e) {
  const cfg = getConfig_();
  if (!cfg.baseUrl || !cfg.apiToken) {
    return onHomepage();
  }
  const msgId = e && e.gmail && e.gmail.messageId;
  const accessToken = e && e.gmail && e.gmail.accessToken;
  if (!msgId || !accessToken) {
    return onHomepage();
  }
  GmailApp.setCurrentMessageAccessToken(accessToken);
  const msg = GmailApp.getMessageById(msgId);
  const thread = msg.getThread();
  const threadId = thread.getId();
  const senderDomain = extractDomain_(msg.getFrom());
  const subject = scrubEmails_(msg.getSubject()).slice(0, 200);
  const bodyText = scrubEmails_(msg.getPlainBody()).slice(0, 3500);

  let analysis;
  try {
    analysis = callAPI_('/api/v1/integrations/gmail/analyze', 'POST', {
      thread_id: threadId,
      message_id: msgId,
      sender_domain: senderDomain,
      subject: subject,
      body_text: bodyText,
    });
  } catch (err) {
    return CardService.newCardBuilder()
      .setHeader(CardService.newCardHeader().setTitle('AV Rental RMA Tracker'))
      .addSection(CardService.newCardSection()
        .addWidget(CardService.newTextParagraph().setText('Error analyzing email: ' + err.message)))
      .build();
  }

  const pf = analysis.prefill || {};
  const matches = [];
  if (analysis.matched_units && analysis.matched_units.length) {
    matches.push('Unit SN: <b>' + analysis.matched_units.map(function (u) { return u.unit_code; }).join(', ') + '</b>');
  }
  if (analysis.matched_suppliers && analysis.matched_suppliers.length) {
    matches.push('Supplier: <b>' + analysis.matched_suppliers.map(function (s) { return s.label; }).join(', ') + '</b>');
  }
  matches.push('Confidence: <b>' + String(analysis.confidence || 'low').toUpperCase() + '</b>');
  matches.push('Sender Domain: <b>' + (senderDomain || 'unknown') + '</b>');

  const card = CardService.newCardBuilder()
    .setHeader(CardService.newCardHeader()
      .setTitle('RMA Tracking Assistant')
      .setSubtitle(analysis.already_subscribed ? 'Thread Subscribed' : 'New RMA Candidate'));

  const summarySec = CardService.newCardSection()
    .setHeader('Detected Matches')
    .addWidget(CardService.newTextParagraph().setText(matches.join('<br>')));
  if (analysis.existing_shipment_id) {
    summarySec.addWidget(CardService.newTextParagraph()
      .setText('Matched existing RMA shipment: <b>' + analysis.existing_shipment_id + '</b>'));
  }
  card.addSection(summarySec);

  const formSec = CardService.newCardSection()
    .setHeader('Pre-filled RMA Details')
    .addWidget(CardService.newTextInput().setFieldName('unit_code').setTitle('Unit Code / SN').setValue(pf.unit_code || ''))
    .addWidget(CardService.newTextInput().setFieldName('partner_label').setTitle('Supplier / Service Center').setValue(pf.partner_label || ''))
    .addWidget(CardService.newTextInput().setFieldName('rma_number').setTitle('RMA Number').setValue(pf.rma_number || ''))
    .addWidget(CardService.newTextInput().setFieldName('carrier').setTitle('Carrier').setValue(pf.carrier || ''))
    .addWidget(CardService.newTextInput().setFieldName('tracking_number').setTitle('Tracking Number').setValue(pf.tracking_number || ''))
    .addWidget(CardService.newTextInput().setFieldName('status').setTitle('Status').setValue(pf.status || 'At Supplier Bench'))
    .addWidget(CardService.newTextInput().setFieldName('estimated_delivery').setTitle('ETA (YYYY-MM-DD)').setValue(pf.estimated_delivery || ''))
    .addWidget(CardService.newDecoratedText()
      .setText('Keep subscribed to thread')
      .setSwitchControl(CardService.newSwitch()
        .setFieldName('keep_subscribed')
        .setValue('true')
        .setSelected(true)));

  const commonParams = {
    thread_id: threadId,
    message_id: msgId,
    sender_domain: senderDomain,
    subject: subject,
    existing_shipment_id: analysis.existing_shipment_id || '',
    subscription_id: analysis.subscription ? analysis.subscription.id : '',
  };

  if (analysis.already_subscribed && analysis.subscription) {
    formSec.addWidget(CardService.newTextButton()
      .setText('Sync Latest Reply Now')
      .setTextButtonStyle(CardService.TextButtonStyle.FILLED)
      .setOnClickAction(CardService.newAction().setFunctionName('syncSingleThread').setParameters(commonParams)));
    formSec.addWidget(CardService.newTextButton()
      .setText('Unsubscribe Thread')
      .setOnClickAction(CardService.newAction().setFunctionName('unsubscribeThread').setParameters(commonParams)));
  } else {
    if (analysis.existing_shipment_id) {
      formSec.addWidget(CardService.newTextButton()
        .setText('Link Existing RMA & Subscribe')
        .setTextButtonStyle(CardService.TextButtonStyle.FILLED)
        .setOnClickAction(CardService.newAction().setFunctionName('linkExistingRMA').setParameters(commonParams)));
    }
    formSec.addWidget(CardService.newTextButton()
      .setText('Create RMA & Subscribe')
      .setTextButtonStyle(analysis.existing_shipment_id ? CardService.TextButtonStyle.TEXT : CardService.TextButtonStyle.FILLED)
      .setOnClickAction(CardService.newAction().setFunctionName('createNewRMA').setParameters(commonParams)));
  }

  card.addSection(formSec);
  return card.build();
}

function subscribe_(e, createShipment) {
  const params = e.parameters || {};
  const form = e.formInput || {};
  const keepSub = Boolean(form.keep_subscribed);
  const res = callAPI_('/api/v1/integrations/gmail/subscribe', 'POST', {
    thread_id: params.thread_id,
    message_id: params.message_id,
    shipment_id: createShipment ? '' : params.existing_shipment_id,
    create_shipment: createShipment,
    unit_code: form.unit_code || '',
    partner_label: form.partner_label || '',
    rma_number: form.rma_number || '',
    carrier: form.carrier || '',
    tracking_number: form.tracking_number || '',
    status: form.status || 'At Supplier Bench',
    estimated_delivery: form.estimated_delivery || '',
    sender_domain: params.sender_domain || '',
    subject: params.subject || '',
  });
  if (keepSub && res.subscription && res.sync_url) {
    const subs = getLocalSubs_();
    subs[params.thread_id] = {
      id: res.subscription.id,
      shipment_id: res.shipment.id,
      sync_url: res.sync_url,
      last_message_id: params.message_id || '',
    };
    saveLocalSubs_(subs);
    ensureSyncTrigger_();
  }
  const msg = 'RMA ' + res.shipment.id + (keepSub ? ' linked & subscribed.' : ' created.');
  return CardService.newActionResponseBuilder()
    .setNotification(CardService.newNotification().setText(msg))
    .build();
}

function createNewRMA(e) { return subscribe_(e, true); }
function linkExistingRMA(e) { return subscribe_(e, false); }

function syncSingleThread(e) {
  const params = e.parameters || {};
  const subs = getLocalSubs_();
  const entry = subs[params.thread_id];
  if (!entry || !entry.sync_url) {
    return CardService.newActionResponseBuilder()
      .setNotification(CardService.newNotification().setText('Thread sync token not found locally; re-subscribe.'))
      .build();
  }
  const result = syncOneThread_(params.thread_id, entry);
  return CardService.newActionResponseBuilder()
    .setNotification(CardService.newNotification().setText('Sync result: ' + result))
    .build();
}

function unsubscribeThread(e) {
  const params = e.parameters || {};
  if (params.subscription_id) {
    callAPI_('/api/v1/integrations/gmail/subscriptions/' + encodeURIComponent(params.subscription_id), 'DELETE');
  }
  const subs = getLocalSubs_();
  delete subs[params.thread_id];
  saveLocalSubs_(subs);
  return CardService.newActionResponseBuilder()
    .setNotification(CardService.newNotification().setText('Thread unsubscribed from AV Rental.'))
    .build();
}

function ensureSyncTrigger_() {
  const triggers = ScriptApp.getProjectTriggers();
  for (let i = 0; i < triggers.length; i++) {
    if (triggers[i].getHandlerFunction() === 'syncSubscribedThreads') {
      return;
    }
  }
  ScriptApp.newTrigger('syncSubscribedThreads').timeBased().everyMinutes(5).create();
}

function syncOneThread_(threadId, entry) {
  const thread = GmailApp.getThreadById(threadId);
  if (!thread) return 'thread-missing';
  const msgs = thread.getMessages();
  let startIdx = 0;
  if (entry.last_message_id) {
    for (let i = 0; i < msgs.length; i++) {
      if (msgs[i].getId() === entry.last_message_id) {
        startIdx = i + 1;
        break;
      }
    }
  }
  let ingested = 0;
  for (let i = startIdx; i < msgs.length; i++) {
    const m = msgs[i];
    const mid = m.getId();
    const resp = callAPI_(entry.sync_url, 'POST', {
      thread_id: threadId,
      message_id: mid,
      sender_domain: extractDomain_(m.getFrom()),
      subject: scrubEmails_(m.getSubject()).slice(0, 200),
      body_text: scrubEmails_(m.getPlainBody()).slice(0, 3500),
    }, null, true);
    if (resp.status === 'ingested') ingested++;
    entry.last_message_id = mid;
  }
  return ingested + ' new reply(ies)';
}

function syncSubscribedThreads() {
  const subs = getLocalSubs_();
  const threadIds = Object.keys(subs);
  for (let i = 0; i < threadIds.length; i++) {
    const tid = threadIds[i];
    try {
      syncOneThread_(tid, subs[tid]);
    } catch (err) {
      console.error('Failed syncing thread ' + tid + ': ' + err.message);
    }
  }
  saveLocalSubs_(subs);
}

function manualSyncAll() {
  syncSubscribedThreads();
  return CardService.newActionResponseBuilder()
    .setNotification(CardService.newNotification().setText('Synced all subscribed RMA threads.'))
    .build();
}
