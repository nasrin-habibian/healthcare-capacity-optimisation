# Mathematical formulation: daily capacity allocation

Let:
- \(i \in I\) denote patient origin regions;
- \(j \in J\) denote receiving facilities;
- \(d_i\) be demand from origin \(i\);
- \(c_j\) be capacity at facility \(j\);
- \(t_{ij}\) be the travel/transfer penalty;
- \(P\) be the penalty for unmet demand;
- \(x_{ij}\\) be the integer number of patients from origin \(i\) assigned to facility \(j\);
- \(u_i\\) be integer unmet demand from origin \(i\).

The model is:

\[
\\min_{x,u} \quad \sum_{i\in I}\sum_{j\in J} t_{ij}x_{ij}
+ P\sum_{i\in I}u_i
\]

subject to:

\[
\sum_{j\in J}x_{ij}+u_i=d_i \quad \\forall i\in I
\]

\[
\sum_{i\in I}x_{ij}\leq c_j \quad \\forall j\in J
\]

\[
x_{ij},u_i\in\\mathbb{Z}_{\geq 0}
\]

In independent operation, cross-region assignment variables are fixed to zero. In collaborative operation, they are eligible subject to facility capacity. For the experiment benchmark, daily arrivals are multiplied by the planning horizon. Bed stock is converted to an approximate horizon admission capacity as beds × horizon / mean inpatient length of stay. This is a simplified throughput approximation; it does not model bed turnover by day. A high unmet-demand penalty prioritises serving demand, while the transfer cost discourages unnecessary cross-border allocation.
