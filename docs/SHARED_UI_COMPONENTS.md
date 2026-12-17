\# NEXORA - Shared UI Components



\## 1. Purpose



Provide reusable, consistent, and accessible user interface

components across NEXORA application modules.



The components preserve the shared visual identity and

approved research data presentation rules.



\## 2. Component Inventory



| Component | Macro |

|---|---|

| Page Header | page\_header |

| Status Badge | status\_badge |

| Information Card | information\_card |

| Empty State | empty\_state |

| Unavailable State | unavailable\_state |

| Loading State | loading\_state |

| Error State | error\_state |

| Data Value | data\_value |



\## 3. Implementation Files



\- app/templates/components/ui.html

\- app/templates/components/preview.html

\- app/static/css/components.css

\- app/static/css/main.css

\- app/templates/base.html

\- tests/test\_ui\_components.py

\- docs/UI\_COMPONENTS\_TEST\_RESULTS.txt



\## 4. Integration Example



Import the required macros into a Jinja template.



```jinja

{% from "components/ui.html" import

&#x20;   page\_header,

&#x20;   status\_badge,

&#x20;   information\_card,

&#x20;   data\_value

%}

```



Example usage:



```jinja

{{ page\_header("Page title") }}



{{ status\_badge("Completed", "success") }}



{{ information\_card("Example count", 5) }}



{{ data\_value(none) }}

```



The numerical value in this example is synthetic.



\## 5. Data Presentation Rules



\- Confirmed zero values must remain zero.

\- Missing values must be displayed as Not available.

\- Empty results must remain distinct from unavailable evidence.

\- Recommendation scores must not be presented as probabilities.

\- Unsupported results must not be fabricated.

\- Loading states must reflect actual processing activity.

\- Error states must use safe user-facing messages.



\## 6. Supported Status Variants



\- success

\- warning

\- error

\- neutral



Unsupported variants use the neutral style.



\## 7. Design and Accessibility



The components reuse the shared NEXORA design tokens.



Custom component classes use the nx- prefix to reduce

potential stylesheet conflicts.



The implementation supports responsive layouts,

keyboard navigation, visible keyboard focus,

reduced-motion preferences, and accessible loading status.



The shared skip link provides keyboard access to the

main content region.



\## 8. Development Preview



The preview template contains synthetic values for

development and visual validation only.



It is rendered through an isolated local development server.



No public application route is introduced for this preview.



\## 9. Validation



Automated tests cover component rendering, missing values,

confirmed zero values, status variants, HTML escaping,

stylesheet delivery, accessibility markup,

and preview route protection.



Visual validation covers desktop and mobile layouts.



The original shared CSS was restored and its integrity

verified before the final visual recheck.



Execution evidence is maintained in:



docs/UI\_COMPONENTS\_TEST\_RESULTS.txt



\## 10. Dependencies



No additional external packages are introduced.



The approved research environment remains unchanged.



\## 11. Integration Status



Shared UI components: Implemented.



Module-specific adoption and final integrated validation:

Pending.



\## 12. Ownership



Owner: Platform and Integration Lead.
