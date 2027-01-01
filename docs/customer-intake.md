# Customer intake and job enquiries

Public company intake, staff review, dated job enquiries, and optional AI extraction. Follow the [migration steps](../README.md) after pulling this change.

## Site setup

Before enabling public forms, configure an ERPNext Address Template for each trading country or set a default template. Review the country and address links before approval. An unknown country or a matching address shared with another record stops approval.

## Public forms

- Company details: [http://avrental.localhost:18080/customer_intake](http://avrental.localhost:18080/customer_intake)
- Dated rental or crew enquiry: [http://avrental.localhost:18080/job_enquiry](http://avrental.localhost:18080/job_enquiry)

Public intake is off on new installations. Enable it in Customer Intake Settings after testing. Guests can then submit without an account. Reply links expire after 48 hours, on replacement or after one successful reply. Staff link enquiries to customers. Each form uses a honeypot, a one-time arithmetic question, a per-network hourly rate limit, GDPR consent, and a retention note. Uploads are private PDF, JPEG, PNG or WebP files of at most 5 MiB. A successful intake returns a reference such as `CIN-2026-00001`. Keep the tokenised link from a **Needs info** email to update the same record.

The existing signed-in catalogue request stays at `/rental_request`. A job enquiry stores the dated brief and can link to an intake or Customer. Staff then continue on `/rental_request` or the usual hold and quote path.

## Staff review

Open **AV Rental → Customer Intake**. Statuses are Draft, Submitted, Needs info, Approved and Rejected.

- **Approve Intake** matches an existing Customer on VAT number, then CRO number, then a non-generic email domain. It creates or updates the Customer, accounts and production Contacts, billing and shipping Addresses, and the insurance and credit fields. A second approval returns the same Customer.
- Credit-account approval and the approved limit need an accounts or manager role.
- **Request More Info** emails the accounts contact a link back to `/customer_intake?token=...`.
- **Job Enquiry** can link a Customer. Continue quoting from the existing rental request review.

Customer records keep COI insurer, policy, cover, expiry and file. The daily scheduler reminds the customer 30, 14, 7 and 0 days before expiry, and after it has expired.

## Optional AI extraction

AI is off by default. Open **Customer Intake Settings**:

1. Tick **Enable AI-Assisted Intake**.
2. Set **AI Base URL** to an OpenAI-compatible origin.
3. Set **AI Model**.
4. Set **AI API Key** if the server requires one. Local servers often leave it empty.
5. Leave **Redact AI Logs** on unless you need the raw excerpt for a local debug session.

Local examples:

```text
Ollama:     http://127.0.0.1:11434/v1     model llama3.2
llama.cpp:  http://127.0.0.1:8080/v1      model the served alias
```

On the Customer Intake list or form, use **Extract With AI**, paste an email or enquiry or attach a text PDF, and review the Draft. **Confirm AI Draft** moves it to Submitted. Extraction never approves a Customer. If the endpoint is missing or AI is off, the action fails and the public forms keep working.

Each call writes an **AI Intake Log** with the model, host, and a redacted prompt and response when that option is on.

## Security notes

`av_rental.api` methods still reject Guest. The only Guest methods are the intake challenge, tokenised form read, intake submit and enquiry submit. Those methods create or complete intake records. They do not create Customers.
