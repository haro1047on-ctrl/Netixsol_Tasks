# Week 15 Day 3: Mathematical Vehicle Routing Problem (VRP) Formulation

## 1. Mathematical MILP Formulation (CVRP + Time Windows + Pickup-Delivery)

Let $G = (V, A)$ be the directed Lahore road network where $V = \{0\} \cup C$ ($0$ is the RaftarExpress Hub depot, $C = \{1, \dots, n\}$ are customer stops), and $K = \{1, \dots, m\}$ is the fleet of motorbike riders (each with capacity $Q = 25\text{ kg}$).

### Decision Variables
- $x_{ijk} \in \{0, 1\}$: $1$ if rider $k \in K$ traverses road arc $(i, j) \in A$, else $0$.
- $t_{ik} \ge 0$: Arrival time of rider $k$ at stop $i \in V$.
- $u_{ik} \ge 0$: Cumulative parcel weight (or load) carried by rider $k$ after serving stop $i$.

### Objective Function
Minimize total road kilometers across the 800-rider fleet plus late-SLA penalties and workload imbalance:
$$\min \sum_{k \in K} \sum_{(i,j) \in A} d_{ij} x_{ijk} + \lambda \sum_{i \in C} \max(0, t_i - l_i)$$
where $d_{ij}$ is the OSRM road distance (km) and $l_i$ is customer $i$'s SLA deadline (e.g. 1:00 PM priority window).

### Key Constraints
1. **Exact Visit (Degree)**: Every order stop $i \in C$ is served once: $\sum_{k \in K} \sum_{j \in V} x_{ijk} = 1$.
2. **Flow Conservation**: $\sum_{j \in V} x_{jik} = \sum_{j \in V} x_{ijk} \quad \forall i \in C, k \in K$.
3. **25 kg Bike Capacity**: $\sum_{i \in C} w_i \sum_{j \in V} x_{ijk} \le Q = 25\text{ kg} \quad \forall k \in K$.
4. **Time Windows & Subtour Elimination**:
   $$t_{ik} + \tau_{ij} + s_i - M(1 - x_{ijk}) \le t_{jk}, \quad e_i \le t_{ik} \le l_i$$
   where $\tau_{ij}$ is OSRM travel time and $s_i$ is service/COD-collection duration.
5. **Pickup-and-Delivery Precedence (PDP)**: For pair $(p, d)$, same rider $k$ must serve $p$ before $d$: $t_{pk} + \tau_{pd} \le t_{dk}$.
6. **Prayer / Meal Breaks**: Forbidden service interval $[B_{\text{start}}, B_{\text{end}}]$ per rider shift.

---

## 2. Core VRP Variants in RaftarExpress
- **CVRP (Capacitated VRP)**: Enforces the 25 kg motorbike thermal box limit.
- **VRPTW (VRP with Time Windows)**: Enforces strict "before 1:00 PM" express customer deadlines.
- **PDP (Pickup & Delivery Problem)**: Pairs restaurant pickups directly with customer dropoffs on the same bike.
- **MDVRP (Multi-Depot VRP)**: Routes across RaftarExpress's 6 Lahore hubs (Gulberg, Model Town, DHA, Johar, Mall Rd, Bahria).

---

## 3. Why VRP is NP-Hard
- Even with 1 rider and infinite capacity ($m=1, Q=\infty$), VRP reduces directly to the **Traveling Salesperson Problem (TSP)**, a classical Karp NP-hard problem with $(n-1)! / 2$ tours.
- Adding capacity $Q = 25\text{ kg}$ embeds the **Bin Packing Problem** (NP-hard) on top of TSP. With $n=18$ stops per rider across 800 riders, exact enumeration is astronomically intractable, motivating **OR-Tools Guided Local Search + Metaheuristics**.
