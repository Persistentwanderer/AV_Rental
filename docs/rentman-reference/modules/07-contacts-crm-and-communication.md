# 07 — Contacts, CRM and communication

Contacts is the central directory for clients, suppliers and venues. Communication brings together notifications, sent emails and received notes.

[Back to package overview](../README.md)

## Contents

1. Contacts — Contacts list
2. Contacts — Data
3. Contacts — Contact persons
4. Contacts — Payment
5. Contacts — Electronic invoicing
6. Contacts — History log
7. Contact configuration — Salutations and extra fields
8. Communication — Communication log
9. Communication — Emails sent
10. Communication — Notes received
11. Communication — Email templates

## 1. Contacts — Contacts list

### Contact directory

Contacts stores clients, suppliers and venues in a central directory organised into folders.

**Reference:** RM-173 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Folders
- Clients
- Suppliers
- Venues

**Actions:** **Import**, **Export**, **Display projects**

### Contact record tabs

A contact record has five tabs.

**Reference:** RM-174 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Data
- Contact persons
- Payment
- Electronic invoicing
- History log

## 2. Contacts — Data

### Contact addresses

A contact can store separate visiting, mailing and billing addresses.

**Reference:** RM-175 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Visiting address
- Mailing address
- Billing address

### Contact financial identifiers

Contact data includes banking and VAT information.

**Reference:** RM-176 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Bank details
- VAT details

### Contact travel information

Contacts store travel distance and travel time.

**Reference:** RM-177 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Travel distance
- Travel time

**Configuration and dependencies:**

- Projects automatically calculate travel distance and time to the venue.

### Linked contact records

The contact's Data tab links to related projects, invoices and communication.

**Reference:** RM-178 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Linked projects
- Invoices
- Communication

**Actions:** **Display projects**

### Automatic project notes

A contact can define notes that are automatically applied to projects.

**Reference:** RM-179 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Automatic project notes

### Customer discount groups

Discount groups, such as Rental and Sales, are linked to customers as well as to equipment.

**Reference:** RM-180 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Discount groups

## 3. Contacts — Contact persons

### Contact persons

The Contact persons tab stores the people associated with a contact.

**Reference:** RM-181 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Contact persons

**Configuration and dependencies:**

- A contact person can be selected on a project and appears on the invoice.

## 4. Contacts — Payment

### Contact payment settings

Each contact has a Payment tab.

**Reference:** RM-182 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Configuration and dependencies:**

- Workspace configuration includes Payment terms and Payment methods.

## 5. Contacts — Electronic invoicing

### Contact electronic invoicing settings

Each contact has an Electronic invoicing tab.

**Reference:** RM-183 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Configuration and dependencies:**

- Invoice previews validate UBL-2.3, ZUGFeRD / Factur-X and Peppol BIS 3.0.

## 6. Contacts — History log

### Contact history

The History log tab records the history of the contact.

**Reference:** RM-184 · **Plan:** History Logs add-on · **Verified live:** yes

## 7. Contact configuration — Salutations and extra fields

### Custom salutations

Salutations used for contacts are customisable.

**Reference:** RM-185 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Salutations

### Extra input fields

Extra input fields allow the workspace to capture additional custom information.

**Reference:** RM-186 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Extra input fields

## 8. Communication — Communication log

### Communication log

The Communication log lists web notifications and messages, with links to the related items.

**Reference:** RM-187 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Web notifications
- Messages
- Links to related items

## 9. Communication — Emails sent

### Sent email log

Emails sent records outgoing emails and their sending status.

**Reference:** RM-188 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Sending status
- Recipients
- BCC

## 10. Communication — Notes received

### Received notes

Notes received stores incoming notes, which can be assigned and marked as open or handled.

**Reference:** RM-189 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Assignee
- Open
- Handled

**Actions:** **Assign**, **Mark as open**, **Mark as handled**

### Email notes integration

Email notes integrates email with notes in Rentman.

**Reference:** RM-190 · **Plan:** Not specified · **Verified live:** yes

## 11. Communication — Email templates

### Configurable email templates

Email templates are configurable.

**Reference:** RM-191 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Email templates

## Summary workflow

This workflow summarises the documented capabilities; it is not a record of a separately executed end-to-end test.

1. Create or import client, supplier and venue contacts and organise them into folders.
2. Record addresses, bank and VAT details, contact persons, payment settings and electronic invoicing settings.
3. Define automatic project notes for contacts that require recurring instructions.
4. Select the contact and contact person on projects and invoices.
5. Review related communication from the contact or through the Communication module.
6. Assign received notes and mark them as handled once processed.

## Cross-module dependencies

| Source | Relationship |
|---|---|
| Projects | Use contacts as clients and venues. |
| Subrentals and Purchase orders | Use contacts as suppliers. |
| Invoices | Use the client's billing, payment and electronic invoicing information. |
| Salutations and Extra input fields | Customise contact data. |

## Details not recorded

- The file formats supported by contact import and export were not recorded.
- The individual fields on the Contact persons, Payment and Electronic invoicing tabs were not recorded.
- The setup details of the Email notes integration were not recorded.
