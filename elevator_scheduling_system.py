import re
import random
import tkinter as tk
from tkinter import ttk
from dataclasses import dataclass

# ============================================================
# ELEVATOR SCHEDULING SYSTEM
# Same core logic as the original version, with a simpler
# multi-page (tabbed) GUI for easier demonstration.
# ============================================================

MAX_LOAD = 300
STEP_DELAY = 700
MOVE_DELAY = 1000


# ============================================================
# PHASE 1 - LINKED LIST, QUEUE, STACK
# ============================================================

class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    """Singly linked list: insert, delete and traverse."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def append(self, data):
        node = Node(data)
        if self.tail:
            self.tail.next = node
        else:
            self.head = node
        self.tail = node
        self.size += 1

    def insert_front(self, data):
        node = Node(data)
        node.next = self.head
        self.head = node
        if self.tail is None:
            self.tail = node
        self.size += 1

    def pop_front(self):
        if not self.head:
            return None
        node = self.head
        self.head = node.next
        if self.head is None:
            self.tail = None
        self.size -= 1
        return node.data

    def remove(self, data):
        current = self.head
        previous = None

        while current:
            if current.data == data:
                if previous:
                    previous.next = current.next
                else:
                    self.head = current.next

                if current is self.tail:
                    self.tail = previous

                self.size -= 1
                return True

            previous = current
            current = current.next

        return False

    def __iter__(self):
        current = self.head
        while current:
            yield current.data
            current = current.next

    def to_list(self):
        return list(self)

    def is_empty(self):
        return self.head is None

    def __len__(self):
        return self.size


class LinkedQueue:
    """FIFO queue implemented using LinkedList."""

    def __init__(self):
        self._list = LinkedList()

    def enqueue(self, item):
        self._list.append(item)

    def dequeue(self):
        return self._list.pop_front()

    def remove(self, item):
        return self._list.remove(item)

    def is_empty(self):
        return self._list.is_empty()

    def __len__(self):
        return len(self._list)

    def __iter__(self):
        return iter(self._list)


class LinkedStack:
    """LIFO stack implemented using LinkedList."""

    def __init__(self):
        self._list = LinkedList()

    def push(self, item):
        self._list.insert_front(item)

    def pop(self):
        return self._list.pop_front()

    def peek(self):
        return self._list.head.data if self._list.head else None

    def is_empty(self):
        return self._list.is_empty()

    def __len__(self):
        return len(self._list)

    def __iter__(self):
        return iter(self._list)


def evaluate_expression(expression, variables):
    """Infix -> postfix -> evaluation using LinkedStack."""

    precedence = {"+": 1, "-": 1, "*": 2, "/": 2}
    tokens = re.findall(r"\d+\.?\d*|[A-Za-z_]\w*|[()+\-*/]", expression)

    output = []
    operators = LinkedStack()

    for token in tokens:
        if token[0].isdigit() or token[0].isalpha() or token[0] == "_":
            output.append(token)

        elif token in precedence:
            while (
                not operators.is_empty()
                and operators.peek() in precedence
                and precedence[operators.peek()] >= precedence[token]
            ):
                output.append(operators.pop())
            operators.push(token)

        elif token == "(":
            operators.push(token)

        else:  # ")"
            while not operators.is_empty() and operators.peek() != "(":
                output.append(operators.pop())

            if operators.is_empty():
                raise ValueError("Unbalanced )")

            operators.pop()

    while not operators.is_empty():
        op = operators.pop()
        if op == "(":
            raise ValueError("Unbalanced (")
        output.append(op)

    values = LinkedStack()

    for token in output:
        if token in precedence:
            b = values.pop()
            a = values.pop()

            if a is None or b is None:
                raise ValueError("Bad expression")

            if token == "+":
                values.push(a + b)
            elif token == "-":
                values.push(a - b)
            elif token == "*":
                values.push(a * b)
            else:
                values.push(a / b)

        elif token[0].isdigit():
            values.push(float(token))

        else:
            if token not in variables:
                raise ValueError("Unknown variable")
            values.push(float(variables[token]))

    result = values.pop()

    if result is None or not values.is_empty():
        raise ValueError("Bad expression")

    return result


# ============================================================
# PHASE 2 - BST AND GRAPH WITH BFS
# ============================================================

class TreeNode:
    def __init__(self, floor):
        self.floor = floor
        self.count = 1
        self.left = None
        self.right = None


class FloorTrafficBST:
    """BST keyed by floor number; count = requests from that floor."""

    def __init__(self):
        self.root = None

    def insert(self, floor):
        if self.root is None:
            self.root = TreeNode(floor)
            return

        current = self.root

        while True:
            if floor == current.floor:
                current.count += 1
                return

            if floor < current.floor:
                if current.left is None:
                    current.left = TreeNode(floor)
                    return
                current = current.left
            else:
                if current.right is None:
                    current.right = TreeNode(floor)
                    return
                current = current.right

    def search(self, floor):
        current = self.root

        while current:
            if floor == current.floor:
                return current

            if floor < current.floor:
                current = current.left
            else:
                current = current.right

        return None

    def inorder(self):
        result = []
        self._inorder(self.root, result)
        return result

    def _inorder(self, node, result):
        if node:
            self._inorder(node.left, result)
            result.append((node.floor, node.count))
            self._inorder(node.right, result)

    def preorder(self):
        result = []
        self._preorder(self.root, result)
        return result

    def _preorder(self, node, result):
        if node:
            result.append((node.floor, node.count))
            self._preorder(node.left, result)
            self._preorder(node.right, result)

    def postorder(self):
        result = []
        self._postorder(self.root, result)
        return result

    def _postorder(self, node, result):
        if node:
            self._postorder(node.left, result)
            self._postorder(node.right, result)
            result.append((node.floor, node.count))


class BuildingGraph:
    """Adjacency-list graph. Each floor is a node."""

    def __init__(self, top_floor):
        self.adj = {floor: [] for floor in range(top_floor + 1)}

        for floor in range(top_floor):
            self.adj[floor].append(floor + 1)
            self.adj[floor + 1].append(floor)

    def bfs_nearest(self, start, targets):
        """BFS returns the nearest target floor and the path."""

        visited = {start}
        queue = LinkedQueue()
        queue.enqueue((start, [start]))

        while not queue.is_empty():
            floor, path = queue.dequeue()

            if floor in targets and floor != start:
                return floor, path

            for neighbor in self.adj[floor]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.enqueue((neighbor, path + [neighbor]))

        return None, []


# ============================================================
# PHASE 3 - SEARCHING AND SORTING
# ============================================================

def merge_sort(items, key=lambda x: x):
    """O(n log n)."""

    if len(items) <= 1:
        return list(items)

    middle = len(items) // 2

    left = merge_sort(items[:middle], key)
    right = merge_sort(items[middle:], key)

    result = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    return result + left[i:] + right[j:]


def insertion_sort(items, key=lambda x: x):
    """O(n^2) worst case."""

    result = list(items)

    for i in range(1, len(result)):
        current = result[i]
        j = i - 1

        while j >= 0 and key(result[j]) > key(current):
            result[j + 1] = result[j]
            j -= 1

        result[j + 1] = current

    return result


def linear_search(items, target, key=lambda x: x):
    """O(n). Returns item and number of comparisons."""

    comparisons = 0

    for item in items:
        comparisons += 1

        if key(item) == target:
            return item, comparisons

    return None, comparisons


def binary_search(sorted_items, target, key=lambda x: x):
    """O(log n). Input must already be sorted."""

    low = 0
    high = len(sorted_items) - 1
    comparisons = 0

    while low <= high:
        middle = (low + high) // 2
        comparisons += 1

        value = key(sorted_items[middle])

        if value == target:
            return sorted_items[middle], comparisons

        if value < target:
            low = middle + 1
        else:
            high = middle - 1

    return None, comparisons


# ============================================================
# PHASE 4 - DYNAMIC PROGRAMMING + GREEDY
# ============================================================

def knapsack_select(items, capacity_kg, tick):
    """
    0/1 Knapsack using dynamic programming.
    Long-waiting passengers receive higher priority.
    """

    UNIT = 5
    capacity = max(capacity_kg, 0) // UNIT
    count = len(items)

    weights = [p.weight // UNIT for p in items]
    values = [1 + (tick - p.request_tick) // 3 for p in items]

    dp = [[0] * (capacity + 1) for _ in range(count + 1)]

    for i in range(1, count + 1):
        for c in range(capacity + 1):
            dp[i][c] = dp[i - 1][c]

            if weights[i - 1] <= c:
                value = dp[i - 1][c - weights[i - 1]] + values[i - 1]

                if value > dp[i][c]:
                    dp[i][c] = value

    chosen = []
    c = capacity

    # Backtracking through the DP table reconstructs the chosen set.
    for i in range(count, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            chosen.append(items[i - 1])
            c -= weights[i - 1]

    return chosen[::-1]


# ============================================================
# DATA RECORDS
# ============================================================

@dataclass
class Passenger:
    pid: int
    start_floor: int
    destination: int
    direction: str
    weight: int
    request_tick: int
    status: str = "WAITING"


@dataclass
class TripRecord:
    pid: int
    start: int
    dest: int
    total_ticks: int
    fare: float


# ============================================================
# ELEVATOR LOGIC
# ============================================================

class Elevator:
    def __init__(self, top_floor):
        self.current_floor = 0
        self.direction = "UP"
        self.top_floor = top_floor

        # Linked List stores passengers inside the elevator.
        self.passengers = LinkedList()

        # Stack stores the latest elevator actions.
        self.action_stack = LinkedStack()

    def load(self):
        return sum(p.weight for p in self.passengers)

    def targets(self, system):
        targets = {p.destination for p in self.passengers}

        free_capacity = MAX_LOAD - self.load()

        targets.update(
            p.start_floor
            for p in system.waiting_queue
            if p.weight <= free_capacity
        )

        return targets

    def step(self, system):
        mode = system.mode_var.get()

        # 1. DROP OFF
        to_drop = []

        for passenger in self.passengers:
            if passenger.destination == self.current_floor:
                if (
                    mode == "GREEDY"
                    or (
                        self.direction == "UP"
                        and passenger.destination > passenger.start_floor
                    )
                    or (
                        self.direction == "DOWN"
                        and passenger.destination < passenger.start_floor
                    )
                ):
                    to_drop.append(passenger)

        for passenger in to_drop:
            self.passengers.remove(passenger)
            system.finish_trip(passenger)
            self.action_stack.push(
                f"P{passenger.pid} dropped at F{self.current_floor}"
            )

        # 2. PICK UP
        here = [
            p
            for p in system.waiting_queue
            if p.start_floor == self.current_floor
        ]

        chosen = knapsack_select(
            here,
            MAX_LOAD - self.load(),
            system.tick
        )

        for passenger in chosen:
            system.waiting_queue.remove(passenger)
            passenger.status = "IN LIFT"

            self.passengers.append(passenger)

            self.action_stack.push(
                f"P{passenger.pid} picked at F{self.current_floor}"
            )

            system.add_event(
                f"IN: P{passenger.pid} "
                f"({passenger.weight}kg, "
                f"load {self.load()}/{MAX_LOAD})"
            )

        for passenger in here:
            if passenger not in chosen:
                system.add_event(
                    f"FULL: P{passenger.pid} waits "
                    f"(DP selected others)"
                )

        # 3. DECIDE DIRECTION
        if mode == "GREEDY":
            self.greedy_redirect(system)

        elif self.is_round_complete(system):
            self.reverse_direction(system)

    def greedy_redirect(self, system):
        """Greedy: move toward the nearest target found by BFS."""

        floor, path = system.graph.bfs_nearest(
            self.current_floor,
            self.targets(system)
        )

        if floor is None:
            return

        new_direction = "UP" if floor > self.current_floor else "DOWN"

        if new_direction != self.direction:
            self.direction = new_direction

            system.add_event(
                f"GREEDY: nearest F{floor} -> {new_direction}"
            )

    def is_round_complete(self, system):
        if self.direction == "UP" and self.current_floor == self.top_floor:
            return True

        if self.direction == "DOWN" and self.current_floor == 0:
            return True

        for passenger in self.passengers:
            if (
                self.direction == "UP"
                and passenger.destination > self.current_floor
            ):
                return False

            if (
                self.direction == "DOWN"
                and passenger.destination < self.current_floor
            ):
                return False

        for passenger in system.waiting_queue:
            if (
                self.direction == "UP"
                and passenger.start_floor > self.current_floor
            ):
                return False

            if (
                self.direction == "DOWN"
                and passenger.start_floor < self.current_floor
            ):
                return False

        return True

    def reverse_direction(self, system):
        old_direction = self.direction

        self.direction = (
            "DOWN" if old_direction == "UP" else "UP"
        )

        system.add_event(
            f"ROUND FINISHED: "
            f"{old_direction} -> {self.direction}"
        )

    def move(self):
        before = self.current_floor

        if (
            self.direction == "UP"
            and self.current_floor < self.top_floor
        ):
            self.current_floor += 1

        elif (
            self.direction == "DOWN"
            and self.current_floor > 0
        ):
            self.current_floor -= 1

        return self.current_floor != before


# ============================================================
# GUI - MULTI PAGE VERSION
# ============================================================

class ElevatorSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Elevator Scheduling System")
        self.root.geometry("1150x760")
        self.root.minsize(1000, 680)

        self.TOP_FLOOR = 10
        self.graph = BuildingGraph(self.TOP_FLOOR)

        self.mode_var = tk.StringVar(value="SCAN")
        self.fare_var = tk.StringVar(value="2 + 1.5 * D")
        self.pid_var = tk.StringVar(value="1")
        # StringVars let us validate the exact text entered before converting it.
        self.start_val = tk.StringVar(value="0")
        self.dest_val = tk.StringVar(value="5")
        self.floor_vcmd = (self.root.register(self.validate_floor_input), "%P")
        self.weight_var = tk.IntVar(value=65)

        self.after_id = None

        self.init_state()
        self.setup_style()
        self.setup_ui()
        self.update_all_pages()

    # --------------------------------------------------------
    # STATE
    # --------------------------------------------------------

    def init_state(self):
        self.elevator = Elevator(self.TOP_FLOOR)
        self.waiting_queue = LinkedQueue()
        self.history = []
        self.traffic = FloorTrafficBST()

        self.completed_passengers = 0
        self.pid_counter = 1
        self.tick = 0
        self.distance = 0
        self.revenue = 0.0
        self.running = False

    # --------------------------------------------------------
    # STYLE
    # --------------------------------------------------------

    def setup_style(self):
        """Visual styling only; simulation and scheduling logic are unchanged."""
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        self.colors = {
            "navy": "#14243A",
            "navy_light": "#203650",
            "accent": "#16A6A1",
            "accent_dark": "#10827E",
            "background": "#F3F6FA",
            "surface": "#FFFFFF",
            "surface_alt": "#EAF0F6",
            "text": "#243449",
            "muted": "#6B7C91",
            "border": "#D9E2EC",
            "green": "#16865B",
            "red": "#D65353",
            "blue": "#3478C7",
        }

        self.root.configure(bg=self.colors["background"])
        style.configure(".", font=("Segoe UI", 10))
        style.configure("TFrame", background=self.colors["background"])
        style.configure("Card.TFrame", background=self.colors["surface"])
        style.configure("TLabel", background=self.colors["background"],
                        foreground=self.colors["text"], font=("Segoe UI", 10))
        style.configure("Muted.TLabel", foreground=self.colors["muted"],
                        font=("Segoe UI", 9))
        style.configure("Title.TLabel", background=self.colors["navy"],
                        foreground="#FFFFFF", font=("Segoe UI", 21, "bold"))
        style.configure("Subtitle.TLabel", background=self.colors["navy"],
                        foreground="#C7D5E5", font=("Segoe UI", 10))
        style.configure("Section.TLabel", font=("Segoe UI", 12, "bold"),
                        foreground=self.colors["navy"])
        style.configure("MetricValue.TLabel", font=("Segoe UI", 17, "bold"),
                        foreground=self.colors["navy"], background=self.colors["surface"])
        style.configure("MetricCaption.TLabel", font=("Segoe UI", 9),
                        foreground=self.colors["muted"], background=self.colors["surface"])
        style.configure("TLabelFrame", background=self.colors["surface"],
                        bordercolor=self.colors["border"], relief="solid")
        style.configure("TLabelFrame.Label", background=self.colors["surface"],
                        foreground=self.colors["navy"], font=("Segoe UI", 10, "bold"))
        style.configure("TButton", font=("Segoe UI", 9, "bold"),
                        padding=(12, 8), background=self.colors["surface_alt"],
                        foreground=self.colors["navy"], borderwidth=0)
        style.map("TButton",
                  background=[("active", "#DCE8F2"), ("pressed", "#CFDCE8")],
                  foreground=[("disabled", "#91A0B2")])
        style.configure("Accent.TButton", background=self.colors["accent"],
                        foreground="#FFFFFF")
        style.map("Accent.TButton",
                  background=[("active", self.colors["accent_dark"]),
                              ("pressed", self.colors["accent_dark"])],
                  foreground=[("active", "#FFFFFF")])
        style.configure("Danger.TButton", background="#FCE9E9",
                        foreground="#B83D3D")
        style.map("Danger.TButton", background=[("active", "#F7D8D8")])
        style.configure("TEntry", padding=7, fieldbackground="#FFFFFF")
        style.configure("TCombobox", padding=6, fieldbackground="#FFFFFF")
        style.configure("TSpinbox", padding=6, fieldbackground="#FFFFFF")
        style.configure("TNotebook", background=self.colors["background"],
                        borderwidth=0, tabmargins=(3, 8, 3, 0))
        style.configure("TNotebook.Tab", padding=(18, 11),
                        font=("Segoe UI", 9, "bold"),
                        background="#E5ECF3", foreground=self.colors["muted"])
        style.map("TNotebook.Tab",
                  background=[("selected", self.colors["surface"])],
                  foreground=[("selected", self.colors["accent_dark"])])
        style.configure("Treeview", rowheight=29, font=("Segoe UI", 9),
                        background="#FFFFFF", fieldbackground="#FFFFFF",
                        foreground=self.colors["text"], borderwidth=0)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"),
                        background="#EAF0F6", foreground=self.colors["navy"],
                        padding=(8, 8), relief="flat")
        style.map("Treeview", background=[("selected", "#D8F0EE")],
                  foreground=[("selected", self.colors["navy"])])
        style.configure("Horizontal.TProgressbar",
                        troughcolor="#E5ECF3", background=self.colors["accent"])

    def setup_ui(self):
        # Header
        header = tk.Frame(self.root, bg=self.colors["navy"], height=92)
        header.pack(fill="x")
        header.pack_propagate(False)

        heading_area = tk.Frame(header, bg=self.colors["navy"])
        heading_area.pack(side="left", padx=25, pady=15)
        ttk.Label(heading_area, text="ELEVATOR SCHEDULING SYSTEM",
                  style="Title.TLabel").pack(anchor="w")
        ttk.Label(heading_area,
                  text="DATA STRUCTURES & ALGORITHMS  •  LIVE SIMULATOR",
                  style="Subtitle.TLabel").pack(anchor="w", pady=(3, 0))

        header_tag = tk.Label(
            header, text="PROJECT DEMO", bg=self.colors["navy_light"],
            fg="#D9F7F4", font=("Segoe UI", 9, "bold"),
            padx=14, pady=8
        )
        header_tag.pack(side="right", padx=25)

        # Main notebook
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=18, pady=(14, 8))

        self.simulation_page = ttk.Frame(self.notebook, padding=10)
        self.search_page = ttk.Frame(self.notebook, padding=10)
        self.report_page = ttk.Frame(self.notebook, padding=10)
        self.ds_page = ttk.Frame(self.notebook, padding=10)

        self.notebook.add(self.simulation_page, text="  ◉  Live Simulation  ")
        self.notebook.add(self.search_page, text="  ⌕  Search & Sort  ")
        self.notebook.add(self.report_page, text="  ▤  System Report  ")
        self.notebook.add(self.ds_page, text="  ◈  Data Structures  ")

        self.status_var = tk.StringVar(value="System ready")
        footer = tk.Frame(self.root, bg=self.colors["navy"], height=32)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        tk.Label(footer, textvariable=self.status_var, anchor="w",
                 bg=self.colors["navy"], fg="#D6E1ED",
                 font=("Segoe UI", 9)).pack(fill="both", padx=18)

        self.setup_simulation_page()
        self.setup_search_page()
        self.setup_report_page()
        self.setup_ds_page()

    def setup_simulation_page(self):
        page = self.simulation_page

        # Request controls
        controls = ttk.LabelFrame(page, text="  Passenger request controls  ", padding=12)
        controls.pack(fill="x", pady=(0, 10))

        fields = ttk.Frame(controls)
        fields.pack(fill="x")
        field_specs = [
            ("FROM FLOOR", 0), ("TO FLOOR", 1), ("WEIGHT (KG)", 2),
            ("SCHEDULING MODE", 3), ("FARE FORMULA", 4)
        ]
        for label, col in field_specs:
            ttk.Label(fields, text=label, style="Muted.TLabel").grid(
                row=0, column=col, sticky="w", padx=(5, 8), pady=(0, 5)
            )

        ttk.Spinbox(fields, from_=0, to=self.TOP_FLOOR,
                    textvariable=self.start_val, width=9,
                    validate="key", validatecommand=self.floor_vcmd).grid(
            row=1, column=0, sticky="ew", padx=5
        )
        ttk.Spinbox(fields, from_=0, to=self.TOP_FLOOR,
                    textvariable=self.dest_val, width=9,
                    validate="key", validatecommand=self.floor_vcmd).grid(
            row=1, column=1, sticky="ew", padx=5
        )
        ttk.Combobox(fields, textvariable=self.weight_var,
                     values=[55, 65, 75, 90], state="readonly",
                     width=10).grid(row=1, column=2, sticky="ew", padx=5)
        ttk.Combobox(fields, textvariable=self.mode_var,
                     values=["SCAN", "GREEDY"], state="readonly",
                     width=13).grid(row=1, column=3, sticky="ew", padx=5)
        ttk.Entry(fields, textvariable=self.fare_var, width=18).grid(
            row=1, column=4, sticky="ew", padx=5
        )
        for col in range(5):
            fields.columnconfigure(col, weight=1)

        actions = ttk.Frame(controls)
        actions.pack(fill="x", pady=(12, 0))
        ttk.Button(actions, text="＋  Add Passenger",
                   style="Accent.TButton", command=self.add_request).pack(side="left")
        ttk.Button(actions, text="⚡  Stress Test",
                   command=self.stress_test).pack(side="left", padx=8)
        ttk.Button(actions, text="↻  Reset Simulation",
                   style="Danger.TButton", command=self.reset).pack(side="left")
        ttk.Label(actions,
                  text="You can add requests while the simulation is running.",
                  style="Muted.TLabel").pack(side="right", padx=4)

        # Main simulation area
        middle = ttk.Frame(page)
        middle.pack(fill="both", expand=True)

        left = ttk.Frame(middle)
        left.pack(side="left", fill="both", expand=True)

        right = ttk.Frame(middle, width=300)
        right.pack(side="right", fill="y", padx=(12, 0))
        right.pack_propagate(False)

        building_card = ttk.LabelFrame(left, text="  Building overview  ", padding=6)
        building_card.pack(fill="both", expand=True)

        canvas_frame = ttk.Frame(building_card)
        canvas_frame.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(
            canvas_frame, bg="#F8FAFD", width=650, height=430,
            highlightthickness=0, bd=0
        )
        self.canvas_scrollbar = ttk.Scrollbar(
            canvas_frame, orient="vertical", command=self.canvas.yview
        )
        self.canvas.configure(yscrollcommand=self.canvas_scrollbar.set)
        self.canvas_scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.bind("<MouseWheel>", self._scroll_simulation)

        status_card = ttk.LabelFrame(right, text="  Live system status  ", padding=9)
        status_card.pack(fill="x")
        self.sim_status = tk.Text(
            status_card, width=34, height=13, state="disabled",
            font=("Consolas", 9), bg="#F8FAFD", fg="#26384D",
            relief="flat", padx=10, pady=9, wrap="word",
            highlightthickness=1, highlightbackground="#E1E8F0"
        )
        self.sim_status.pack(fill="x")

        events_card = ttk.LabelFrame(right, text="  Recent activity  ", padding=9)
        events_card.pack(fill="both", expand=True, pady=(10, 0))
        self.sim_log = tk.Text(
            events_card, width=34, height=10, state="disabled",
            font=("Consolas", 9), bg="#14243A", fg="#D7E6F3",
            insertbackground="#FFFFFF", relief="flat", padx=10, pady=9,
            wrap="word"
        )
        self.sim_log.pack(fill="both", expand=True)

        # Waiting queue
        queue_frame = ttk.LabelFrame(
            page, text="  Waiting queue  •  FIFO order  ", padding=8
        )
        queue_frame.pack(fill="x", pady=(10, 0))
        self.queue_table = ttk.Treeview(
            queue_frame, columns=("PID", "From", "To", "Weight", "Status"),
            show="headings", height=4
        )
        for column, width in [
            ("PID", 90), ("From", 100), ("To", 100),
            ("Weight", 120), ("Status", 150)
        ]:
            self.queue_table.heading(column, text=column)
            self.queue_table.column(column, width=width, anchor="center")
        self.queue_table.pack(fill="x", padx=2, pady=(0, 4))
        ttk.Label(
            queue_frame,
            text="Passengers are selected automatically while respecting the 300 kg elevator capacity.",
            style="Muted.TLabel"
        ).pack(anchor="w", padx=3)

    def setup_requests_page(self):
        page = self.requests_page

        top = ttk.Frame(page)
        top.pack(fill="x", padx=30, pady=20)

        ttk.Label(
            top,
            text="Create Passenger Request",
            style="Heading.TLabel"
        ).grid(row=0, column=0, columnspan=6, pady=10)

        ttk.Label(top, text="From Floor:").grid(
            row=1, column=0, padx=6, pady=6
        )

        ttk.Spinbox(
            top,
            from_=0,
            to=self.TOP_FLOOR,
            textvariable=self.start_val,
            width=8,
            validate="key",
            validatecommand=self.floor_vcmd
        ).grid(row=1, column=1, padx=6)

        ttk.Label(top, text="To Floor:").grid(
            row=1, column=2, padx=6
        )

        ttk.Spinbox(
            top,
            from_=0,
            to=self.TOP_FLOOR,
            textvariable=self.dest_val,
            width=8,
            validate="key",
            validatecommand=self.floor_vcmd
        ).grid(row=1, column=3, padx=6)

        ttk.Button(
            top,
            text="ADD REQUEST",
            command=self.add_request
        ).grid(row=1, column=4, padx=10)

        ttk.Button(
            top,
            text="STRESS TEST",
            command=self.stress_test
        ).grid(row=1, column=5, padx=10)

        ttk.Label(
            top,
            text="Algorithm:"
        ).grid(row=2, column=0, pady=12)

        ttk.Combobox(
            top,
            textvariable=self.mode_var,
            values=["SCAN", "GREEDY"],
            state="readonly",
            width=12
        ).grid(row=2, column=1, sticky="w")

        ttk.Label(
            top,
            text="Fare Formula:"
        ).grid(row=2, column=2)

        ttk.Entry(
            top,
            textvariable=self.fare_var,
            width=20
        ).grid(row=2, column=3, sticky="w")

        ttk.Label(
            page,
            text="Waiting Queue (FIFO)",
            style="Heading.TLabel"
        ).pack(pady=(10, 8))

        self.queue_table = ttk.Treeview(
            page,
            columns=("PID", "From", "To", "Weight", "Status"),
            show="headings",
            height=14
        )

        for column, width in [
            ("PID", 80),
            ("From", 100),
            ("To", 100),
            ("Weight", 120),
            ("Status", 140)
        ]:
            self.queue_table.heading(column, text=column)
            self.queue_table.column(
                column,
                width=width,
                anchor="center"
            )

        self.queue_table.pack(
            fill="x",
            padx=30,
            pady=5
        )

        ttk.Label(
            page,
            text="Passenger weights are used by the 300 kg capacity rule.",
        ).pack(pady=8)

    # --------------------------------------------------------
    # PAGE 3 - SEARCH AND SORT
    # --------------------------------------------------------

    def setup_search_page(self):
        page = self.search_page
        container = ttk.Frame(page)
        container.pack(fill="both", expand=True, padx=35, pady=25)

        ttk.Label(container, text="Passenger lookup",
                  style="Section.TLabel").pack(anchor="w")
        ttk.Label(container,
                  text="Search active passengers first, then completed trip history.",
                  style="Muted.TLabel").pack(anchor="w", pady=(3, 18))

        search_card = ttk.LabelFrame(container, text="  Search by passenger ID  ",
                                     padding=16)
        search_card.pack(fill="x")
        row = ttk.Frame(search_card)
        row.pack(fill="x")
        ttk.Label(row, text="Passenger ID (example: 3)").pack(side="left")
        ttk.Entry(row, textvariable=self.pid_var, width=14).pack(
            side="left", padx=12
        )
        ttk.Button(row, text="⌕  Search passenger",
                   style="Accent.TButton",
                   command=self.search_passenger).pack(side="left")

        explanation = ttk.LabelFrame(container, text="  Search process  ", padding=14)
        explanation.pack(fill="x", pady=14)
        ttk.Label(
            explanation,
            text=("1. Linear Search checks passengers who are waiting or inside the lift.\n"
                  "2. If the passenger is not active, completed trips are ordered using Insertion Sort.\n"
                  "3. Binary Search checks the sorted trip history."),
            justify="left", style="TLabel"
        ).pack(anchor="w")

        result_card = ttk.LabelFrame(container, text="  Search result  ", padding=8)
        result_card.pack(fill="both", expand=True)
        self.search_result = tk.Text(
            result_card, height=12, state="disabled",
            font=("Consolas", 10), bg="#F8FAFD", fg="#243449",
            relief="flat", padx=12, pady=12, wrap="word"
        )
        self.search_result.pack(fill="both", expand=True)

    def setup_report_page(self):
        page = self.report_page
        top = ttk.Frame(page)
        top.pack(fill="x", padx=25, pady=(15, 10))
        ttk.Label(top, text="Simulation report",
                  style="Section.TLabel").pack(side="left")
        ttk.Button(top, text="↻  Generate / Refresh",
                   style="Accent.TButton",
                   command=self.show_report).pack(side="right")

        report_card = ttk.LabelFrame(page, text="  Detailed results  ", padding=8)
        report_card.pack(fill="both", expand=True, padx=25, pady=(0, 18))
        self.report_box = tk.Text(
            report_card, state="disabled", font=("Consolas", 10),
            bg="#F8FAFD", fg="#243449", relief="flat",
            padx=16, pady=14, wrap="none"
        )
        scrollbar = ttk.Scrollbar(report_card, orient="vertical",
                                  command=self.report_box.yview)
        self.report_box.configure(yscrollcommand=scrollbar.set)
        self.report_box.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def setup_ds_page(self):
        page = self.ds_page
        ttk.Label(page, text="Data structures & algorithms",
                  style="Section.TLabel").pack(anchor="w", padx=25, pady=(18, 4))
        ttk.Label(page,
                  text="A quick guide to the techniques used by the elevator scheduler.",
                  style="Muted.TLabel").pack(anchor="w", padx=25, pady=(0, 12))

        info = tk.Text(
            page, height=24, font=("Consolas", 10),
            state="normal", bg="#FFFFFF", fg="#243449",
            relief="flat", padx=22, pady=18, wrap="word",
            highlightthickness=1, highlightbackground="#D9E2EC"
        )
        data = """
PHASE 1  |  LINEAR DATA STRUCTURES
────────────────────────────────────────────────────────
1. Linked List
   Stores passengers inside the elevator. Supports insertion,
   deletion and traversal.

2. Queue
   Waiting passengers are stored in FIFO order. BFS also uses
   this queue.

3. Stack
   Stores recent elevator actions in LIFO order and is used
   for fare expression evaluation.


PHASE 2  |  TREES AND GRAPHS
────────────────────────────────────────────────────────
4. Binary Search Tree (BST)
   Stores floor request counts. The report displays inorder,
   preorder and postorder traversals.

5. Graph + BFS
   Each floor is a graph node connected to adjacent floors.
   BFS finds the nearest target floor.


PHASE 3  |  SEARCHING AND SORTING
────────────────────────────────────────────────────────
6. Linear Search
   Searches waiting and in-lift passengers.

7. Binary Search
   Searches completed trip history.

8. Insertion Sort
   Sorts trip history before binary search.

9. Merge Sort
   Sorts elevator stops and identifies the slowest trips.


PHASE 4  |  ALGORITHMS
────────────────────────────────────────────────────────
10. Dynamic Programming – 0/1 Knapsack
    Selects passengers without exceeding the 300 kg capacity.
    Waiting time contributes to passenger priority.

11. Greedy Algorithm
    GREEDY mode moves toward the nearest target. BFS is used
    to identify that target.


SYSTEM CONFIGURATION
────────────────────────────────────────────────────────
Capacity                 300 kg
Starting floor           Ground floor (F0)
Top floor                F10
Default fare formula     2 + 1.5 * D
D                        Number of floors travelled
"""
        info.insert("1.0", data)
        info.config(state="disabled")
        info.pack(fill="both", expand=True, padx=25, pady=(0, 20))

    def validate_floor_input(self, proposed_value):
        """Allow only whole-number floor values from 0 through 10."""
        if proposed_value == "":
            return True  # Permit clearing the field while editing.
        if not proposed_value.isdigit():
            return False
        return 0 <= int(proposed_value) <= self.TOP_FLOOR

    def add_request(self):
        start_text = self.start_val.get().strip()
        destination_text = self.dest_val.get().strip()

        if (not re.fullmatch(r"[0-9]+", start_text)
                or not re.fullmatch(r"[0-9]+", destination_text)):
            self.add_event("Enter whole-number floors from 0 to 10 only.")
            return

        start = int(start_text)
        destination = int(destination_text)

        if not (0 <= start <= self.TOP_FLOOR
                and 0 <= destination <= self.TOP_FLOOR):
            self.add_event("Floor numbers must be between 0 and 10.")
            return

        if start == destination:
            self.add_event("Start and destination must be different.")
            return

        self.create_request(
            start,
            destination,
            weight=self.weight_var.get()
        )

    def create_request(
        self,
        start,
        destination,
        weight=None,
        autostart=True
    ):
        if weight is None:
            weight = random.choice([55, 65, 75, 90])

        direction = (
            "UP"
            if destination > start
            else "DOWN"
        )

        passenger = Passenger(
            self.pid_counter,
            start,
            destination,
            direction,
            weight,
            self.tick
        )

        self.pid_counter += 1

        self.waiting_queue.enqueue(passenger)

        # BST records request from this floor.
        self.traffic.insert(start)

        self.add_event(
            f"New: P{passenger.pid} "
            f"F{start}->F{destination} "
            f"({weight}kg)"
        )

        if autostart:
            self.start_loop()
        self.update_queue_table()

    def stress_test(self):
        """
        Creates the same 10 requests every time.
        Five begin at the lobby so the capacity/DP behavior
        can be demonstrated.
        """

        self.reset()

        rng = random.Random(42)

        starts = (
            [0] * 5
            + [
                rng.randint(0, self.TOP_FLOOR)
                for _ in range(5)
            ]
        )

        for start in starts:
            destination = rng.randint(
                0,
                self.TOP_FLOOR
            )

            while destination == start:
                destination = rng.randint(
                    0,
                    self.TOP_FLOOR
                )

            weight = rng.choice(
                [55, 65, 75, 90]
            )

            self.create_request(
                start,
                destination,
                weight,
                autostart=False
            )

        self.start_loop()

    # --------------------------------------------------------
    # SIMULATION LOOP
    # --------------------------------------------------------

    def start_loop(self):
        if not self.running:
            self.running = True
            self.run_loop()

    def run_loop(self):
        if not self.running:
            return

        self.tick += 1

        self.elevator.step(self)
        self.update_all_pages()

        if (
            self.waiting_queue.is_empty()
            and self.elevator.passengers.is_empty()
        ):
            self.running = False

            self.add_event(
                f"All done. Mode={self.mode_var.get()} "
                f"distance={self.distance}"
            )

            self.update_all_pages()
            return

        self.after_id = self.root.after(
            STEP_DELAY,
            self.move_elevator
        )

    def move_elevator(self):
        if self.elevator.move():
            self.distance += 1

        self.update_all_pages()

        self.after_id = self.root.after(
            MOVE_DELAY,
            self.run_loop
        )

    def finish_trip(self, passenger):
        distance = abs(
            passenger.destination
            - passenger.start_floor
        )

        try:
            fare = evaluate_expression(
                self.fare_var.get(),
                {"D": distance}
            )
        except (ValueError, ZeroDivisionError):
            fare = 0.0
            self.add_event(
                "Bad fare formula -> fare 0"
            )

        self.revenue += fare
        self.completed_passengers += 1

        passenger.status = "DONE"

        self.history.append(
            TripRecord(
                passenger.pid,
                passenger.start_floor,
                passenger.destination,
                self.tick - passenger.request_tick,
                round(fare, 2)
            )
        )

        self.add_event(
            f"OUT: P{passenger.pid} "
            f"F{passenger.destination} "
            f"fare={fare:.2f}"
        )

    # --------------------------------------------------------
    # SEARCH
    # --------------------------------------------------------

    def search_passenger(self):
        try:
            pid = int(self.pid_var.get())
        except ValueError:
            self.add_event(
                "Enter a numeric passenger ID."
            )
            return

        # Linear search in unsorted current passengers.
        pool = (
            list(self.waiting_queue)
            + self.elevator.passengers.to_list()
        )

        passenger, comparisons = linear_search(
            pool,
            pid,
            key=lambda p: p.pid
        )

        if passenger:
            message = (
                f"LINEAR SEARCH\n"
                f"P{pid} found.\n"
                f"Status: {passenger.status}\n"
                f"Route: F{passenger.start_floor}"
                f" -> F{passenger.destination}\n"
                f"Weight: {passenger.weight} kg\n"
                f"Comparisons: {comparisons}"
            )

            self.show_search_result(message)
            self.add_event(
                f"LINEAR: P{pid} found "
                f"({comparisons} comparisons)"
            )
            return

        # Insertion sort first, then binary search.
        ordered = insertion_sort(
            self.history,
            key=lambda trip: trip.pid
        )

        trip, binary_comparisons = binary_search(
            ordered,
            pid,
            key=lambda trip: trip.pid
        )

        if trip:
            message = (
                f"BINARY SEARCH\n"
                f"P{pid} found in completed trips.\n"
                f"Route: F{trip.start} -> F{trip.dest}\n"
                f"Fare: {trip.fare:.2f}\n"
                f"Comparisons: {binary_comparisons}\n\n"
                f"History was first sorted using "
                f"Insertion Sort."
            )

            self.show_search_result(message)

            self.add_event(
                f"BINARY: P{pid} found "
                f"({binary_comparisons} comparisons)"
            )
        else:
            message = (
                f"P{pid} was not found.\n\n"
                f"Linear comparisons: {comparisons}\n"
                f"Binary comparisons: {binary_comparisons}"
            )

            self.show_search_result(message)

            self.add_event(
                f"P{pid} not found"
            )

    def show_search_result(self, message):
        self.search_result.config(state="normal")
        self.search_result.delete("1.0", tk.END)
        self.search_result.insert("1.0", message)
        self.search_result.config(state="disabled")

        self.notebook.select(self.search_page)

    # --------------------------------------------------------
    # REPORT
    # --------------------------------------------------------

    def show_report(self):
        def format_bst(items):
            if not items:
                return "No requests recorded yet."

            return ", ".join(
                f"Floor {floor} ({count} request"
                f"{'' if count == 1 else 's'})"
                for floor, count in items
            )

        # Merge sort is used here to identify the slowest completed trips.
        slowest = merge_sort(
            self.history,
            key=lambda trip: trip.total_ticks
        )[::-1][:3]

        if self.history:
            average = (
                sum(
                    trip.total_ticks
                    for trip in self.history
                )
                / len(self.history)
            )
        else:
            average = 0

        total_requests = self.pid_counter - 1
        waiting = len(self.waiting_queue)
        inside = len(self.elevator.passengers)

        # The stack contains the most recent elevator actions.
        last_actions = list(self.elevator.action_stack)[:5]

        lines = [
            "==================================================",
            "          ELEVATOR SCHEDULING REPORT",
            "==================================================",
            "",
            "1. SIMULATION SUMMARY",
            "---------------------",
            f"Algorithm currently selected : {self.mode_var.get()}",
            f"Total requests created       : {total_requests}",
            f"Passengers completed         : {self.completed_passengers}",
            f"Passengers still waiting     : {waiting}",
            f"Passengers inside elevator   : {inside}",
            f"Elevator distance travelled  : {self.distance} floors",
            f"Total fare collected         : {self.revenue:.2f}",
            f"Average completed trip       : {average:.1f} ticks",
            "",
            "2. CURRENT ELEVATOR STATE",
            "--------------------------",
            f"Current floor                : F{self.elevator.current_floor}",
            f"Direction                    : {self.elevator.direction}",
            f"Current load                 : {self.elevator.load()}/{MAX_LOAD} kg",
            f"Building                     : Ground Floor to F{self.TOP_FLOOR}",
            "",
            "3. HOW THE DATA STRUCTURES ARE BEING USED",
            "-------------------------------------------",
            "Linked List  : stores passengers inside the elevator.",
            "Queue        : keeps waiting passengers in FIFO order.",
            "Stack        : stores the latest elevator actions.",
            "BST          : counts requests made from each floor.",
            "Graph + BFS  : represents floors and finds the nearest target.",
            "",
            "4. HOW THE ALGORITHMS ARE BEING USED",
            "-------------------------------------",
            "0/1 Knapsack : selects passengers without exceeding 300 kg.",
            "SCAN         : moves systematically and reverses at the end.",
            "GREEDY       : moves toward the nearest available target.",
            "Linear Search: checks active/waiting passengers.",
            "Insertion Sort: orders completed trips before binary search.",
            "Binary Search: searches the sorted completed-trip history.",
            "Merge Sort   : orders trips/stops and identifies slow trips.",
            "",
            "5. FLOOR REQUEST ACTIVITY (BST)",
            "-------------------------------",
            f"Inorder   : {format_bst(self.traffic.inorder())}",
            f"Preorder  : {format_bst(self.traffic.preorder())}",
            f"Postorder : {format_bst(self.traffic.postorder())}",
            "",
            "6. SLOWEST COMPLETED TRIPS",
            "---------------------------",
        ]

        if slowest:
            for trip in slowest:
                lines.append(
                    f"P{trip.pid}: Floor {trip.start} -> Floor {trip.dest}, "
                    f"{trip.total_ticks} ticks, fare {trip.fare:.2f}"
                )
        else:
            lines.append("No completed trips yet.")

        lines += [
            "",
            "7. RECENT ELEVATOR ACTIONS",
            "---------------------------",
        ]

        if last_actions:
            lines.extend(
                f"- {action}"
                for action in last_actions
            )
        else:
            lines.append("No elevator actions yet.")

        lines += [
            "",
            "8. COMPLEXITY REFERENCE",
            "------------------------",
            "Linear Search  : O(n)",
            "Binary Search  : O(log n)",
            "Insertion Sort : O(n^2) worst case",
            "Merge Sort     : O(n log n)",
            "BFS            : O(V + E)",
            "0/1 Knapsack   : O(n * capacity)",
            "",
            "INTERPRETATION",
            "--------------",
            "This report summarizes what happened during the live",
            "simulation and shows where each required data structure",
            "and algorithm contributes to the elevator scheduler.",
        ]

        report = "\n".join(lines)

        self.report_box.config(state="normal")
        self.report_box.delete("1.0", tk.END)
        self.report_box.insert("1.0", report)
        self.report_box.config(state="disabled")

        self.notebook.select(self.report_page)

    # --------------------------------------------------------
    # EVENTS
    # --------------------------------------------------------

    def add_event(self, message):
        # Simulation page
        self.sim_log.config(state="normal")
        self.sim_log.insert(
            "1.0",
            f"> {message}\n"
        )
        self.sim_log.config(state="disabled")

        # Keep a simple search/report page result available.
        self.status_var.set(message)

    # --------------------------------------------------------
    # PAGE UPDATES
    # --------------------------------------------------------

    def update_all_pages(self):
        self.update_simulation()
        self.update_queue_table()
        self.update_status()

    def update_status(self):
        state = "RUNNING" if self.running else "IDLE"

        self.status_var.set(
            f"System: {state} | "
            f"Floor: {self.elevator.current_floor} | "
            f"Direction: {self.elevator.direction} | "
            f"Load: {self.elevator.load()}/{MAX_LOAD} kg | "
            f"Waiting: {len(self.waiting_queue)} | "
            f"Completed: {self.completed_passengers}"
        )

    def update_simulation(self):
        self.canvas.delete("all")

        canvas_width = max(
            self.canvas.winfo_width(),
            650
        )

        # Give every floor enough vertical space instead of compressing the
        # whole building into the visible window. The scrollbar handles the
        # extra height.
        canvas_height = max(
            900,
            (self.TOP_FLOOR * 55) + 110
        )

        top_margin = 55
        bottom_margin = 55
        left_x = 120
        right_x = min(
            canvas_width - 120,
            540
        )

        usable_height = (
            canvas_height
            - top_margin
            - bottom_margin
        )

        step = usable_height / self.TOP_FLOOR

        # Floors
        for floor in range(self.TOP_FLOOR + 1):
            y = (
                canvas_height
                - bottom_margin
                - floor * step
            )

            self.canvas.create_line(
                left_x,
                y,
                right_x,
                y,
                fill="#DCE5EF", width=1
            )

            label = "G" if floor == 0 else f"F{floor}"

            self.canvas.create_text(
                left_x - 35,
                y,
                text=label,
                font=("Segoe UI", 10, "bold")
            )

        # Elevator
        elevator_y = (
            canvas_height
            - bottom_margin
            - self.elevator.current_floor * step
        )

        elevator_color = (
            "#2196F3"
            if self.running
            else "#777777"
        )

        self.canvas.create_rectangle(
            left_x + 40,
            elevator_y - 35,
            left_x + 150,
            elevator_y,
            fill=elevator_color,
            outline="black",
            width=2
        )

        arrow = (
            "↑"
            if self.elevator.direction == "UP"
            else "↓"
        )

        self.canvas.create_text(
            left_x + 95,
            elevator_y - 18,
            text=f"{arrow} E1",
            fill="white",
            font=("Arial", 12, "bold")
        )

        inside = ", ".join(
            f"P{p.pid}"
            for p in self.elevator.passengers
        )

        self.canvas.create_text(
            left_x + 95,
            elevator_y - 48,
            text=f"Inside: {inside or '-'}",
            font=("Segoe UI", 9)
        )

        # Waiting passengers by floor
        waiting_by_floor = {}

        for passenger in self.waiting_queue:
            waiting_by_floor.setdefault(
                passenger.start_floor,
                []
            ).append(
                f"P{passenger.pid}"
            )

        for floor, passengers in waiting_by_floor.items():
            y = (
                canvas_height
                - bottom_margin
                - floor * step
            )

            self.canvas.create_text(
                right_x - 70,
                y - 18,
                text="Waiting: " + ", ".join(passengers),
                fill="red",
                anchor="w",
                font=("Segoe UI", 9)
            )

        # Merge sort is used for displayed stops.
        targets = self.elevator.targets(self)

        stops = merge_sort(list(targets))

        if self.elevator.direction == "DOWN":
            stops = stops[::-1]

        # BFS is used for nearest target.
        nearest, path = self.graph.bfs_nearest(
            self.elevator.current_floor,
            targets
        )

        if self.history:
            average = (
                sum(
                    trip.total_ticks
                    for trip in self.history
                )
                / len(self.history)
            )
        else:
            average = 0

        self.canvas.create_text(
            canvas_width / 2,
            20,
            text=(
                f"Mode: {self.mode_var.get()}   |   "
                f"Direction: {self.elevator.direction}"
            ),
            font=("Segoe UI", 13, "bold")
        )

        self.canvas.create_text(
            canvas_width / 2,
            40,
            text=(
                f"Completed: {self.completed_passengers}   |   "
                f"Average trip: {average:.1f} ticks"
            ),
            font=("Segoe UI", 10)
        )

        self.canvas.create_text(
            canvas_width / 2,
            canvas_height - 32,
            text=(
                f"Load: {self.elevator.load()}/{MAX_LOAD} kg   |   "
                f"Distance: {self.distance}   |   "
                f"Revenue: {self.revenue:.1f}"
            ),
            font=("Segoe UI", 10)
        )

        # Right-side status text
        self.sim_status.config(state="normal")
        self.sim_status.delete("1.0", tk.END)

        status = (
            f"Current floor : F{self.elevator.current_floor}\n"
            f"Direction     : {self.elevator.direction}\n"
            f"Mode          : {self.mode_var.get()}\n"
            f"Load          : {self.elevator.load()}/{MAX_LOAD} kg\n"
            f"Waiting       : {len(self.waiting_queue)}\n"
            f"Inside        : {len(self.elevator.passengers)}\n"
            f"Completed     : {self.completed_passengers}\n"
            f"Distance      : {self.distance}\n"
            f"Revenue       : {self.revenue:.2f}\n"
            f"Tick          : {self.tick}\n\n"
            f"Sorted stops  : {stops or '-'}\n"
        )

        if nearest is not None:
            status += (
                f"Nearest (BFS) : F{nearest}\n"
                f"Path          : "
                f"{' -> '.join(map(str, path))}\n"
            )
        else:
            status += "Nearest (BFS) : -\n"

        self.sim_status.insert("1.0", status)
        self.sim_status.config(state="disabled")

        # Make the complete building drawable area scrollable.
        self.canvas.configure(
            scrollregion=(0, 0, canvas_width, canvas_height)
        )

    def _scroll_simulation(self, event):
        """Scroll the live building view with the mouse wheel."""
        self.canvas.yview_scroll(
            int(-1 * (event.delta / 120)),
            "units"
        )

    def update_queue_table(self):
        """Refresh the FIFO waiting queue shown in Live Simulation."""
        if not hasattr(self, "queue_table"):
            return

        for item in self.queue_table.get_children():
            self.queue_table.delete(item)

        # waiting_queue is a LinkedQueue. Iterating over it gives the
        # passengers in FIFO order without removing them.
        for passenger in self.waiting_queue:
            self.queue_table.insert(
                "",
                "end",
                values=(
                    f"P{passenger.pid}",
                    passenger.start_floor,
                    passenger.destination,
                    f"{passenger.weight} kg",
                    passenger.status
                )
            )

        # Force Tkinter to repaint the table immediately.
        self.queue_table.update_idletasks()

    def reset(self):
        if self.after_id:
            try:
                self.root.after_cancel(self.after_id)
            except tk.TclError:
                pass

            self.after_id = None

        self.init_state()

        self.start_val.set(0)
        self.dest_val.set(5)
        self.weight_var.set(65)

        self.sim_log.config(state="normal")
        self.sim_log.delete("1.0", tk.END)
        self.sim_log.config(state="disabled")

        self.search_result.config(state="normal")
        self.search_result.delete("1.0", tk.END)
        self.search_result.config(state="disabled")

        self.report_box.config(state="normal")
        self.report_box.delete("1.0", tk.END)
        self.report_box.config(state="disabled")

        self.update_all_pages()


if __name__ == "__main__":
    root = tk.Tk()
    app = ElevatorSystem(root)
    root.mainloop()
