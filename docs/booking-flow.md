```mermaid
flowchart TD
 A[Customer signs in] --> B[Choose movie and show]
 B --> C[Load seat availability from the SQLite file]
 C --> D[Select seats]
 D --> E[Begin transaction and lock show]
 E --> F{Requested seats available?}
 F -- No --> R[Rollback and show error]
 F -- Yes --> G[Calculate server-side price]
 G --> H[Insert booking and booking seats]
 H --> I{Demo payment succeeds?}
 I -- No --> J[Record failed payment and booking]
 I -- Yes --> K[Record successful payment and confirm]
 J --> L[Commit]
 K --> L
 L --> M[Show confirmation or failure]
```
