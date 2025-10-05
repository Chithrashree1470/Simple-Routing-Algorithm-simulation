import tkinter as tk
from tkinter import ttk, messagebox
import heapq
import math

# --------------------------- CORE CLASSES ---------------------------

class Router:
    def __init__(self, name):
        self.name = name
        self.neighbors = {}  # neighbor_name -> cost
        self.distance_vector = {}
        self.updated = False

    def add_neighbor(self, neighbor, cost):
        self.neighbors[neighbor] = cost
        self.distance_vector[neighbor] = cost

    def initialize_table(self, nodes):
        for n in nodes:
            if n not in self.distance_vector and n != self.name:
                self.distance_vector[n] = float('inf')

    def update_table(self, neighbor_router):
        updated = False
        for dest, neighbor_cost in neighbor_router.distance_vector.items():
            if dest == self.name:
                continue
            new_cost = self.neighbors[neighbor_router.name] + neighbor_cost
            if new_cost < self.distance_vector[dest]:
                self.distance_vector[dest] = new_cost
                updated = True
        self.updated = updated
        return updated

# --------------------------- ALGORITHMS ---------------------------

def distance_vector_algorithm(routers):
    updated = True
    iterations = 0
    while updated:
        updated = False
        iterations += 1
        for router in routers.values():
            for neighbor_name in router.neighbors:
                neighbor = routers[neighbor_name]
                if router.update_table(neighbor):
                    updated = True
    return iterations

def link_state_algorithm(routers):
    results = {}
    for src in routers:
        results[src] = dijkstra(routers, src)
    return results

def dijkstra(routers, start):
    distances = {r: float('inf') for r in routers}
    distances[start] = 0
    pq = [(0, start)]

    while pq:
        dist, current = heapq.heappop(pq)
        if dist > distances[current]:
            continue
        for neighbor, cost in routers[current].neighbors.items():
            new_dist = dist + cost
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                heapq.heappush(pq, (new_dist, neighbor))
    return distances

# --------------------------- GUI APP ---------------------------

class RoutingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Routing Algorithm Simulator")
        self.root.geometry("900x650")
        self.routers = {}
        self.links = []
        self.algorithm = tk.StringVar(value="Distance Vector")

        self.setup_gui()

    def setup_gui(self):
        # Title
        title = tk.Label(self.root, text="Routing Algorithm Simulator (DV & LS)", font=("Arial", 16, "bold"))
        title.pack(pady=10)

        # Dropdown for algorithm
        algo_frame = tk.Frame(self.root)
        algo_frame.pack(pady=5)
        tk.Label(algo_frame, text="Select Algorithm:").grid(row=0, column=0, padx=5)
        algo_menu = ttk.Combobox(algo_frame, textvariable=self.algorithm, values=["Distance Vector", "Link State"], width=25)
        algo_menu.grid(row=0, column=1, padx=5)

        # Link input
        frame = tk.Frame(self.root)
        frame.pack(pady=10)
        tk.Label(frame, text="Router 1:").grid(row=0, column=0)
        tk.Label(frame, text="Router 2:").grid(row=0, column=1)
        tk.Label(frame, text="Cost:").grid(row=0, column=2)

        self.r1 = tk.Entry(frame, width=10)
        self.r1.grid(row=1, column=0)
        self.r2 = tk.Entry(frame, width=10)
        self.r2.grid(row=1, column=1)
        self.cost = tk.Entry(frame, width=10)
        self.cost.grid(row=1, column=2)
        tk.Button(frame, text="Add Link", command=self.add_link, bg="#2196F3", fg="white").grid(row=1, column=3, padx=10)

        # Canvas for topology
        self.canvas = tk.Canvas(self.root, bg="#F0F8FF", width=700, height=350)
        self.canvas.pack(pady=10)

        # Buttons
        tk.Button(self.root, text="Run Simulation", command=self.run_simulation, bg="#4CAF50", fg="white").pack(pady=5)
        tk.Button(self.root, text="Clear All", command=self.clear_all, bg="#f44336", fg="white").pack(pady=5)

    # --------------------- Add Links ---------------------
    def add_link(self):
        r1 = self.r1.get().strip().upper()
        r2 = self.r2.get().strip().upper()
        try:
            cost = int(self.cost.get())
        except ValueError:
            messagebox.showerror("Error", "Enter valid cost!")
            return

        if r1 == r2:
            messagebox.showerror("Error", "Routers must be different!")
            return

        if r1 not in self.routers:
            self.routers[r1] = Router(r1)
        if r2 not in self.routers:
            self.routers[r2] = Router(r2)

        self.routers[r1].add_neighbor(r2, cost)
        self.routers[r2].add_neighbor(r1, cost)
        self.links.append((r1, r2, cost))

        self.draw_topology()
        messagebox.showinfo("Link Added", f"{r1} <--> {r2} (Cost {cost}) added successfully!")

    # --------------------- Draw Topology ---------------------
    def draw_topology(self):
        self.canvas.delete("all")
        nodes = list(self.routers.keys())
        positions = {}
        n = len(nodes)
        if n == 0:
            return

        # Place nodes in a circle
        cx, cy, r = 350, 175, 120
        for i, node in enumerate(nodes):
            angle = (2 * math.pi * i) / n
            x = cx + r * math.cos(angle)
            y = cy + r * math.sin(angle)
            positions[node] = (x, y)
            # Draw node
            self.canvas.create_oval(x-25, y-25, x+25, y+25, fill="#FFCC00", outline="#333", width=2)
            self.canvas.create_text(x, y, text=node, font=("Arial", 12, "bold"))

        # Draw links and costs
        for (r1, r2, cost) in self.links:
            x1, y1 = positions[r1]
            x2, y2 = positions[r2]
            line_width = max(2, 8 - cost)  # smaller cost = thicker line
            self.canvas.create_line(x1, y1, x2, y2, width=line_width, fill="#2196F3")

            # midpoint + perpendicular offset
            midx, midy = (x1 + x2)/2, (y1 + y2)/2
            dx = x2 - x1
            dy = y2 - y1
            length = (dx**2 + dy**2)**0.5
            if length == 0: length = 1
            offset = 20
            px = -dy / length * offset
            py = dx / length * offset
            self.canvas.create_text(midx + px, midy + py, text=str(cost), fill="blue", font=("Arial", 10, "bold"))

    # --------------------- Show Routing Table ---------------------
    def show_routing_table(self, table, router_name):
        top = tk.Toplevel(self.root)
        top.title(f"Routing Table - {router_name}")
        tree = ttk.Treeview(top, columns=("Destination", "Cost"), show="headings")
        tree.heading("Destination", text="Destination")
        tree.heading("Cost", text="Cost")
        tree.pack(fill="both", expand=True)
        for dest, cost in table.items():
            cost_str = "∞" if cost == float('inf') else str(cost)
            tree.insert("", "end", values=(dest, cost_str))

    # --------------------- Run Simulation ---------------------
    def run_simulation(self):
        if not self.routers:
            messagebox.showerror("Error", "No routers added!")
            return

        algo = self.algorithm.get()
        if algo == "Distance Vector":
            for r in self.routers.values():
                r.initialize_table(list(self.routers.keys()))
            iterations = distance_vector_algorithm(self.routers)
            messagebox.showinfo("Simulation Complete", f"Distance Vector converged in {iterations} iterations.")
            for name, router in self.routers.items():
                self.show_routing_table(router.distance_vector, name)
        else:
            results = link_state_algorithm(self.routers)
            messagebox.showinfo("Simulation Complete", f"Link State (Dijkstra) simulation finished.")
            for name, table in results.items():
                self.show_routing_table(table, name)

    # --------------------- Clear ---------------------
    def clear_all(self):
        self.routers = {}
        self.links = []
        self.canvas.delete("all")
        self.r1.delete(0, tk.END)
        self.r2.delete(0, tk.END)
        self.cost.delete(0, tk.END)

# --------------------------- MAIN ---------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = RoutingApp(root)
    root.mainloop()
