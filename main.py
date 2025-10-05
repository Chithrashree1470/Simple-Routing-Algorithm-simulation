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

def distance_vector_algorithm_step(routers):
    updated = False
    for router in routers.values():
        for neighbor_name in router.neighbors:
            neighbor = routers[neighbor_name]
            if router.update_table(neighbor):
                updated = True
    return updated

def dijkstra(routers, start):
    distances = {r: float('inf') for r in routers}
    distances[start] = 0
    pq = [(0, start)]
    prev = {r: None for r in routers}

    while pq:
        dist, current = heapq.heappop(pq)
        if dist > distances[current]:
            continue
        for neighbor, cost in routers[current].neighbors.items():
            new_dist = dist + cost
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                prev[neighbor] = current
                heapq.heappush(pq, (new_dist, neighbor))
    return distances, prev

# --------------------------- GUI APP ---------------------------

class RoutingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Routing Algorithm Simulator")
        self.root.geometry("1000x750")
        self.root.config(bg="#F5F5F5")
        self.routers = {}
        self.links = []
        self.algorithm = tk.StringVar(value="Distance Vector")
        self.dv_iteration_delay = 800  # ms delay for animation
        self.positions = {}  # store node positions for click detection

        self.setup_gui()

    # ---------------- GUI SETUP ----------------
    def setup_gui(self):
        title = tk.Label(
            self.root, text="Routing Algorithm Simulator (DV & LS)",
            font=("Helvetica", 20, "bold"), bg="#F5F5F5", fg="#333"
        )
        title.pack(pady=10)

        # Algorithm selection
        algo_frame = tk.Frame(self.root, bg="#F5F5F5")
        algo_frame.pack(pady=5)
        tk.Label(algo_frame, text="Select Algorithm:", font=("Arial", 12), bg="#F5F5F5").grid(row=0, column=0, padx=5)
        algo_menu = ttk.Combobox(algo_frame, textvariable=self.algorithm, values=["Distance Vector", "Link State"], width=25, font=("Arial", 12))
        algo_menu.grid(row=0, column=1, padx=5)

        # Link input
        frame = tk.Frame(self.root, bg="#F5F5F5")
        frame.pack(pady=10)
        tk.Label(frame, text="Router 1:", font=("Arial", 12), bg="#F5F5F5").grid(row=0, column=0)
        tk.Label(frame, text="Router 2:", font=("Arial", 12), bg="#F5F5F5").grid(row=0, column=1)
        tk.Label(frame, text="Cost:", font=("Arial", 12), bg="#F5F5F5").grid(row=0, column=2)

        self.r1 = tk.Entry(frame, width=10, font=("Arial", 12))
        self.r1.grid(row=1, column=0, padx=5, pady=5)
        self.r2 = tk.Entry(frame, width=10, font=("Arial", 12))
        self.r2.grid(row=1, column=1, padx=5, pady=5)
        self.cost = tk.Entry(frame, width=10, font=("Arial", 12))
        self.cost.grid(row=1, column=2, padx=5, pady=5)
        tk.Button(frame, text="Add Link", command=self.add_link, bg="#2196F3", fg="white", font=("Arial", 12, "bold"), width=12).grid(row=1, column=3, padx=10)

        # Canvas
        self.canvas = tk.Canvas(self.root, bg="#E0F7FA", width=900, height=400)
        self.canvas.pack(pady=10)
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        # Buttons
        btn_frame = tk.Frame(self.root, bg="#F5F5F5")
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Run Simulation", command=self.run_simulation, bg="#4CAF50", fg="white", font=("Arial", 12, "bold"), width=15).grid(row=0, column=0, padx=10)
        tk.Button(btn_frame, text="Clear All", command=self.clear_all, bg="#f44336", fg="white", font=("Arial", 12, "bold"), width=15).grid(row=0, column=1, padx=10)

    # ---------------- Add Link ----------------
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

    # ---------------- Draw Topology ----------------
    def draw_topology(self, highlight_paths=[]):
        self.canvas.delete("all")
        nodes = list(self.routers.keys())
        n = len(nodes)
        if n == 0:
            return

        # Place nodes in a circle
        cx, cy, r = 450, 200, 150
        self.positions = {}
        for i, node in enumerate(nodes):
            angle = (2 * math.pi * i) / n
            x = cx + r * math.cos(angle)
            y = cy + r * math.sin(angle)
            self.positions[node] = (x, y)

        # Draw links first
        for (r1, r2, cost) in self.links:
            x1, y1 = self.positions[r1]
            x2, y2 = self.positions[r2]
            line_color = "#0D47A1"
            if (r1, r2) in highlight_paths or (r2, r1) in highlight_paths:
                line_color = "#FF5722"
            self.canvas.create_line(x1, y1, x2, y2, width=3, fill=line_color)

            # Cost label offset
            midx, midy = (x1 + x2)/2, (y1 + y2)/2
            dx, dy = x2 - x1, y2 - y1
            length = math.hypot(dx, dy) or 1
            offset = 12
            px = -dy / length * offset
            py = dx / length * offset
            self.canvas.create_text(midx + px, midy + py, text=str(cost), font=("Arial", 11, "bold"))

        # Draw nodes on top
        for node, (x, y) in self.positions.items():
            self.canvas.create_oval(x-25, y-25, x+25, y+25, fill="#FFEB3B", outline="#333", width=2)
            self.canvas.create_text(x, y, text=node, font=("Arial", 14, "bold"))

    # ---------------- Canvas Click for LS ----------------
    def on_canvas_click(self, event):
        if self.algorithm.get() != "Link State":
            return
        clicked_node = None
        for node, (x, y) in self.positions.items():
            if (event.x - x)**2 + (event.y - y)**2 <= 25**2:
                clicked_node = node
                break
        if clicked_node:
            _, prev = dijkstra(self.routers, clicked_node)
            highlight_paths = []
            for dest, p in prev.items():
                cur = dest
                while p is not None:
                    highlight_paths.append((cur, p))
                    cur = p
                    p = prev[cur]
            self.draw_topology(highlight_paths)

    # ---------------- Show Routing Table ----------------
    def show_routing_table(self, table, router_name):
        top = tk.Toplevel(self.root)
        top.title(f"Routing Table - {router_name}")
        tree = ttk.Treeview(top, columns=("Destination", "Cost"), show="headings", height=10)
        tree.heading("Destination", text="Destination")
        tree.heading("Cost", text="Cost")
        tree.pack(fill="both", expand=True, padx=10, pady=10)

        style = ttk.Style()
        style.configure("Treeview", font=("Arial", 12))
        style.configure("Treeview.Heading", font=("Arial", 12, "bold"))
        tree.tag_configure("oddrow", background="#f0f0f0")
        tree.tag_configure("evenrow", background="#ffffff")
        tree.tag_configure("shortest", foreground="green", font=("Arial", 12, "bold"))

        for i, dest in enumerate(sorted(table.keys())):
            cost = table[dest]
            cost_str = "∞" if cost == float('inf') else str(cost)
            tag = "evenrow" if i % 2 == 0 else "oddrow"
            if cost != float('inf') and cost == min(table.values()):
                tag = "shortest"
            tree.insert("", "end", values=(dest, cost_str), tags=(tag,))

    # ---------------- Run Simulation ----------------
    def run_simulation(self):
        if not self.routers:
            messagebox.showerror("Error", "No routers added!")
            return

        algo = self.algorithm.get()
        if algo == "Distance Vector":
            for r in self.routers.values():
                r.initialize_table(list(self.routers.keys()))
            self.dv_step(iteration=0)
        else:
            # Draw topology initially
            self.draw_topology()
            # Precompute all LS tables for display
            results = {}
            for src in self.routers:
                distances, _ = dijkstra(self.routers, src)
                results[src] = distances
            messagebox.showinfo("Info", "Click on any router to highlight shortest paths (Link State).")
            for name, table in results.items():
                self.show_routing_table(table, name)

    # ---------------- Distance Vector Step Animation ----------------
    def dv_step(self, iteration):
        updated = distance_vector_algorithm_step(self.routers)
        self.draw_topology()
        iteration += 1
        if updated:
            self.root.after(self.dv_iteration_delay, lambda: self.dv_step(iteration))
        else:
            messagebox.showinfo("Simulation Complete", f"Distance Vector converged in {iteration} iterations.")
            for name, router in self.routers.items():
                self.show_routing_table(router.distance_vector, name)

    # ---------------- Clear ----------------
    def clear_all(self):
        self.routers = {}
        self.links = []
        self.positions = {}
        self.canvas.delete("all")
        self.r1.delete(0, tk.END)
        self.r2.delete(0, tk.END)
        self.cost.delete(0, tk.END)

# --------------------------- MAIN ---------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = RoutingApp(root)
    root.mainloop()
