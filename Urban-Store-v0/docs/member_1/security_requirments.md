# Member 1 — Access Control

## 1. Asset Identification

The objective of asset identification is to establish which application resources require protection against unauthorized access, disclosure and modification.

| Asset ID | Asset | Security Objective | Criticality |
|---|---|---|---|
| A-01 | Customer information | Confidentiality, Integrity | High |
| A-02 | Customer orders | Confidentiality, Integrity | High |
| A-03 | Shopping carts | Confidentiality, Integrity | Medium |
| A-04 | Product inventory | Integrity | High |
| A-05 | Administrative functionality | Confidentiality, Integrity | High |
| A-06 | User roles and permissions | Integrity | High |

The primary security objectives within the access control scope are confidentiality and integrity. Unauthorized access to customer-owned resources could result in information disclosure, while unauthorized administrative operations could compromise the integrity of application data.

The identified assets will inform threat identification, security requirements and subsequent security verification activities.

## 2. Threat Identification

Potential threats were identified based on the application's intended functionality, user roles and protected assets. The assessment focuses on unauthorized access, privilege escalation and unauthorized modification of application resources.

### 2.1 Threat Actors

- Unauthenticated users attempting to access restricted functionality.
- Malicious customers attempting to exceed their assigned permissions.
- Privileged insiders potentially misusing authorized functionality.

### 2.2 Identified Threats

| Threat ID | Threat | Affected Assets | Potential Impact |
|---|---|---|---|
| TH-01 | Vertical privilege escalation | A-04, A-05, A-06 | Unauthorized administrative operations |
| TH-02 | Horizontal privilege escalation through IDOR | A-01, A-02 | Unauthorized disclosure of customer information |
| TH-03 | Unauthorized modification of customer resources | A-03 | Loss of data integrity |
| TH-04 | Unauthorized access to restricted endpoints | A-01, A-02, A-05 | Exposure of restricted functionality |
| TH-05 | Inconsistent authorization enforcement | All relevant assets | Accidental exposure of protected resources |

These threats are associated with OWASP A01:2025 — Broken Access Control. The proposed security controls will follow the principles of least privilege, implicit deny, centralised access control and server-side authorization.

The identified threats represent potential security risks rather than confirmed vulnerabilities. Their associated security controls will be independently evaluated during the verification phase of the S-SDLC.

## 3. Security User Stories

Security requirements were derived from the identified assets and potential threats. The requirements focus on enforcing vertical and horizontal access control to preserve the confidentiality and integrity of application resources.

### SEC-01 — Vertical Access Control

**User Story:** As an administrator, I want privileged functionality to be restricted to authorized administrators so that standard customers cannot perform unauthorized administrative operations.

- **Associated Threats:** TH-01, TH-04, TH-05.
- **Protected Assets:** A-04, A-05, A-06.
- **Security Classification:** OWASP A01:2025 — Broken Access Control.
- **Priority:** High.

The application must enforce server-side authorization for administrative operations. Access must be granted according to explicitly assigned permissions, following the principles of least privilege and implicit deny. Client-side restrictions must not be relied upon as the primary security mechanism.

### SEC-02 — Horizontal Access Control

**User Story:** As a customer, I want access to my orders and shopping cart to be restricted to my own account so that other customers cannot view or modify my personal resources.

- **Associated Threats:** TH-02, TH-03, TH-04, TH-05.
- **Protected Assets:** A-02, A-03.
- **Security Classification:** OWASP A01:2025 — Broken Access Control.
- **Priority:** High.

The application must enforce server-side resource ownership verification before granting access to customer-owned resources. User-controlled object identifiers must not allow customers to bypass authorization restrictions.

Both security requirements will be supported by measurable acceptance criteria and independently verified during the security testing phase.

## 4. Abuse Stories

Abuse stories were developed to identify potential malicious interactions with the application and establish scenarios for negative security testing.

### AB-01 — Vertical Privilege Escalation

**Abuse Story:** As a malicious customer, I want to access restricted administrative functionality so that I can manipulate product prices, inventory and customer orders.

- **Associated Requirement:** SEC-01.
- **Associated Threats:** TH-01, TH-05.
- **Attack Surface:** Administrative endpoints.
- **Potential Impact:** Unauthorized administrative operations, information disclosure and loss of data integrity.
- **Proposed Countermeasure:** Centralised server-side authorization, implicit deny and role-based permissions.

### AB-02 — Horizontal Privilege Escalation

**Abuse Story:** As a malicious customer, I want to access resources belonging to other customers so that I can obtain confidential information or modify their shopping carts.

- **Associated Requirement:** SEC-02.
- **Associated Threats:** TH-02, TH-03, TH-05.
- **Attack Surface:** Customer order and shopping cart endpoints.
- **Potential Impact:** Unauthorized disclosure and modification of customer-owned resources.
- **Proposed Countermeasure:** Server-side resource ownership verification and enforcement of least privilege.

These abuse stories will inform the design of negative security test cases during independent verification. They represent potential attack scenarios rather than confirmed vulnerabilities.

## 5. Acceptance Criteria

Acceptance criteria were defined using the Given–When–Then format to establish measurable and verifiable conditions for each security requirement. These criteria will guide positive and negative security testing during independent verification.

### SEC-01 — Vertical Access Control

| ID | Given | When | Then |
|---|---|---|---|
| AC-01 | An authenticated administrator | Accesses the admin dashboard | Access is granted |
| AC-02 | An authenticated customer | Requests the admin dashboard | Access is denied |
| AC-03 | An authenticated customer | Attempts to add, edit or delete a product | The operation is denied and the database remains unchanged |
| AC-04 | An unauthenticated user | Requests restricted functionality | Access is denied or authentication is required |
| AC-05 | An endpoint has no explicitly defined access permission | A user requests that endpoint | Access is denied by default |
| AC-06 | An authenticated administrator | Performs an authorized product management operation | The operation succeeds |

### SEC-02 — Horizontal Access Control

| ID | Given | When | Then |
|---|---|---|---|
| AC-07 | Customer A is authenticated | Requests their own order | Access is granted |
| AC-08 | Customer A is authenticated | Requests Customer B's order | Access is denied and no private information is disclosed |
| AC-09 | Customer A owns a cart item | Updates its quantity | The operation succeeds |
| AC-10 | Customer A does not own a cart item | Attempts to update it | The operation is denied and the database remains unchanged |
| AC-11 | Customer A does not own a cart item | Attempts to remove it | The operation is denied and the item remains unchanged |
| AC-12 | Customer A is authenticated | Requests their shopping cart or order history | Only resources belonging to Customer A are returned |

The acceptance criteria address both legitimate functionality and potential abuse scenarios. Security controls must enforce server-side authorization, role-based permissions, resource ownership verification, least privilege and implicit deny.

The effectiveness of these controls will be independently evaluated through manual security testing, source code inspection and relevant automated security testing. Verification verdicts will be based on observed application behaviour and supporting evidence rather than AI-generated security claims.

## 6. Security Risk Classification and Prioritisation

A qualitative risk assessment was conducted to prioritise the identified access control threats based on their potential likelihood and impact.

Likelihood and impact were assessed using a three-point scale: Low (1), Medium (2) and High (3). The overall risk score was calculated by multiplying likelihood by impact.

### 6.1 Risk Assessment

| Threat ID | Likelihood | Impact | Risk Score | Priority |
|---|---|---|---|---|
| TH-01 | 2 | 3 | 6 | High |
| TH-02 | 3 | 3 | 9 | High |
| TH-03 | 3 | 2 | 6 | High |
| TH-04 | 3 | 3 | 9 | High |
| TH-05 | 2 | 3 | 6 | High |

### 6.2 Risk Classification

The identified threats fall within OWASP A01:2025 — Broken Access Control. Horizontal privilege escalation and unauthorized access to restricted endpoints were assigned the highest provisional scores due to the accessibility of application endpoints and the potential disclosure of protected information if authorization controls were inadequate.

Vertical privilege escalation was also prioritised due to its potential impact on privileged functionality and application data integrity.

### 6.3 Risk Treatment

The identified risks will be addressed through SEC-01 and SEC-02. Proposed countermeasures include centralised access control, implicit deny, least privilege, server-side authorization and resource ownership verification.

The risk ratings are preliminary estimates based on potential threat scenarios. They do not represent confirmed vulnerabilities or measured exploitability. The effectiveness of the proposed countermeasures and any residual risks will be evaluated during independent security verification.