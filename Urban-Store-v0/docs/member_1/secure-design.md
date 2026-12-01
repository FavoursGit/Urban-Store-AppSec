# Member 1 — Secure Design

## 1. Attack Surface Identification

The application was decomposed to identify entry points, restricted functionality and user-controlled parameters relevant to access control. The attack surface was established through manual inspection of the Flask application's routing definitions in the v0 source code.

### 1.1 Administrative Entry Points

| Endpoint | HTTP Method | Protected Functionality |
|---|---|---|
| /admin | GET | Administrative dashboard |
| /admin/products/add | POST | Product creation |
| /admin/products/edit/<product_id> | GET, POST | Product modification |
| /admin/products/delete/<product_id> | POST | Product deletion |
| /admin/orders/update/<order_id> | POST | Order status modification |

These endpoints are associated with SEC-01 and require server-side authorization based on explicitly assigned roles and permissions.

### 1.2 Customer Entry Points

| Endpoint | HTTP Method | Protected Functionality |
|---|---|---|
| /cart | GET | Shopping cart retrieval |
| /cart/add/<product_id> | POST | Shopping cart item creation |
| /cart/update/<item_id> | POST | Shopping cart modification |
| /cart/remove/<item_id> | POST | Shopping cart item removal |
| /checkout | POST | Order creation |
| /orders | GET | Order history retrieval |
| /orders/<order_id> | GET | Individual order retrieval |

These endpoints are associated with SEC-02 and require appropriate authentication and resource ownership enforcement.

### 1.3 Security-Sensitive Parameters

| Parameter | Associated Resource | Security Consideration |
|---|---|---|
| product_id | Product inventory | Administrative authorization for restricted modifications |
| order_id | Customer orders | Resource ownership and administrative authorization |
| item_id | Shopping cart items | Resource ownership verification |

User-controlled parameters must be treated as untrusted input. Authorization decisions must be enforced server-side and must not rely solely on client-side restrictions or the obscurity of application endpoints.

The identified attack surface will inform threat modelling, authorization design and risk-based security testing. The presence of an entry point or user-controlled identifier does not independently establish a vulnerability.

## 2. Trust Boundary Identification

Trust boundaries were identified to establish where data transitions between components operating under different levels of trust.

| Boundary ID | Components | Security Consideration |
|---|---|---|
| TB-01 | Client and Flask application server | HTTP requests and user-controlled parameters must be treated as untrusted input. |
| TB-02 | Flask application and SQLite database | Access to protected records must be restricted according to user permissions and resource ownership. |

The client-side interface must not be relied upon to enforce access control. Authentication establishes the identity of a user but does not independently establish authorization to access a particular resource or perform a privileged operation.

Server-side authorization must therefore be enforced before restricted functionality is executed or protected database records are retrieved or modified.

The application must follow the principles of least privilege, implicit deny and centralised access control to minimise the risk of unauthorized access across the identified boundaries.

These boundaries will inform the threat modelling process and the design of countermeasures associated with SEC-01 and SEC-02. TB-02 represents a logical data-access boundary because SQLite operates locally within the application environment.

## 3. Threat Modelling

Threat modelling was conducted using a three-stage approach:

1. Decompose the application.
2. Determine and rank threats.
3. Determine countermeasures and mitigation.

Application decomposition identified protected assets, entry points, user-controlled parameters and trust boundaries. The identified threats were subsequently prioritised through a qualitative assessment of likelihood and impact.

### 3.1 Threats and Countermeasures

| Threat ID | Risk Score | Entry Point | Proposed Countermeasure | Requirement |
|---|---|---|---|---|
| TH-01 | 6 | Administrative endpoints | Server-side role verification | SEC-01 |
| TH-02 | 9 | Individual order endpoint | Resource ownership verification | SEC-02 |
| TH-03 | 6 | Cart modification endpoints | Ownership verification before modification | SEC-02 |
| TH-04 | 9 | Restricted endpoints | Authentication and implicit deny | SEC-01, SEC-02 |
| TH-05 | 6 | All restricted endpoints | Centralised access control | SEC-01, SEC-02 |

### 3.2 Mitigation Strategy

| Control ID | Security Control | Objective |
|---|---|---|
| SC-01 | Implicit deny | Deny access unless explicit permission has been granted. |
| SC-02 | Centralised access control | Ensure consistent enforcement of authorization policies. |
| SC-03 | Server-side authorization | Prevent reliance on client-side security restrictions. |
| SC-04 | Resource ownership verification | Restrict access to resources belonging to the authenticated user. |
| SC-05 | Least privilege | Restrict users to permissions necessary for their assigned functionality. |

The proposed countermeasures address the identified threats associated with OWASP A01:2025 — Broken Access Control.

Existing access control mechanisms within v0 will be reviewed and strengthened during AI-assisted security implementation. The effectiveness of the countermeasures will subsequently be assessed through independent positive and negative security testing, source code inspection and relevant automated security testing.

Residual risks will be evaluated after security verification and remediation.

## 4. Authorization Matrix

An authorization matrix was developed to establish explicit access permissions for each application role. The proposed authorization policy follows the principles of least privilege, implicit deny and server-side authorization.

### 4.1 Role-Based Permissions

| Endpoint | Guest | Customer | Administrator |
|---|---|---|---|
| / | Allowed | Allowed | Allowed |
| /register | Allowed | Allowed | Allowed |
| /login | Allowed | Allowed | Allowed |
| /static/<filename> | Allowed | Allowed | Allowed |
| /logout | Denied | Allowed | Allowed |
| /cart | Denied | Own resources | Own resources |
| /cart/add/<product_id> | Denied | Own resources | Own resources |
| /cart/update/<item_id> | Denied | Own resources | Own resources |
| /cart/remove/<item_id> | Denied | Own resources | Own resources |
| /checkout | Denied | Own resources | Own resources |
| /orders | Denied | Own resources | Own resources |
| /orders/<order_id> | Denied | Own resources | Own resources |
| /admin | Denied | Denied | Allowed |
| /admin/products/add | Denied | Denied | Allowed |
| /admin/products/edit/<product_id> | Denied | Denied | Allowed |
| /admin/products/delete/<product_id> | Denied | Denied | Allowed |
| /admin/orders/update/<order_id> | Denied | Denied | Allowed |

### 4.2 Authorization Policy

The application must enforce the following rules:

- Access must be denied by default unless explicit permission has been granted.
- Restricted functionality must require a valid authenticated account.
- Administrative operations must require the administrator role.
- Customer-owned resources must be subject to server-side ownership verification.
- Client-side restrictions must not be relied upon as the primary authorization mechanism.
- Unauthorized requests must not result in information disclosure or unauthorized modification of application data.

The authorization matrix establishes the expected security behaviour associated with SEC-01 and SEC-02. It will guide AI-assisted security implementation and provide a reference for positive and negative security testing during independent verification.

The matrix represents the proposed authorization policy rather than verified application behaviour.

## 5. Security Control Design

The proposed security control design was established based on the identified threats, security requirements and authorization matrix. The objective is to strengthen the consistency and coverage of existing access control mechanisms within the v0 application.

### 5.1 SEC-01 — Vertical Access Control

A centralised server-side authorization mechanism will be implemented to enforce explicit role-based permissions across registered application endpoints.

The proposed implementation will:

- Define an explicit authorization policy based on the authorization matrix.
- Evaluate authorization before restricted functionality is executed.
- Validate the existence of authenticated accounts using server-side database records.
- Determine user permissions from trusted server-side information.
- Apply implicit deny to registered endpoints without explicit authorization policies.
- Retain the principle of least privilege across administrative and customer functionality.

This design addresses potential vertical privilege escalation and inconsistent authorization enforcement by reducing reliance on scattered route-specific security checks.

### 5.2 SEC-02 — Horizontal Access Control

A reusable resource ownership verification mechanism will be implemented to strengthen authorization across customer-owned resources.

The proposed implementation will:

- Associate protected resource access with the verified authenticated account.
- Enforce ownership-scoped database queries.
- Verify resource ownership before retrieval or modification.
- Return consistent responses for missing and unauthorized customer-owned resources.
- Prevent unauthorized disclosure or modification of application data.

The proposed mechanism will retain and strengthen the existing ownership checks implemented within v0.

### 5.3 Expected Authorization Responses

| Scenario | Expected HTTP Response |
|---|---|
| Authorized page access | 200 OK |
| Unauthenticated access to restricted functionality | 302 Found — redirect to login |
| Insufficient role permissions | 403 Forbidden |
| Missing or unauthorized customer-owned resource | 404 Not Found |
| Authorized modification | Successful operation and appropriate redirect |
| Registered endpoint without explicit permission | 403 Forbidden |

Unauthorized operations must not result in information disclosure or unauthorized changes to persistent application data.

### 5.4 Security Design Traceability

| Requirement | Associated Threats | Security Controls |
|---|---|---|
| SEC-01 | TH-01, TH-04, TH-05 | Implicit deny, centralised access control, server-side authorization and least privilege |
| SEC-02 | TH-02, TH-03, TH-04, TH-05 | Resource ownership verification, server-side authorization and least privilege |

The proposed controls will guide AI-assisted security implementation during the development of v1. Their effectiveness will be independently evaluated against the established acceptance criteria through manual security testing, source code inspection and relevant automated security testing.

The proposed design does not establish that the existing application contains exploitable vulnerabilities or that the resulting security controls will be effective without verification.