import csv
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from webscrap import Job, JobScraper
from visualizer import JobVisualizer
import webbrowser

# CSV seçerken uygulamanın bulunduğu klasör açılsın
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class JobApp:

  def __init__(self, root):
    self.root = root
    self.root.title("Software Job Market & Skill Analyzer")
    self.root.geometry("1000x600")

    self.all_jobs = []
    self.filtered_jobs = []
    self.sort_col = None
    self.sort_reverse = False

    self.setup_styles()
    self.create_widgets()

  def setup_styles(self):
    # "clam" teması buton renklerini macOS dahil her sistemde gösterir.
    # (macOS'ta tk.Button arka plan rengini yok sayar, beyaz yazı görünmez.)
    style = ttk.Style(self.root)
    style.theme_use("clam")
    colors = {
        "Green": ("#1E8449", "#196F3D"),
        "Blue": ("#2471A3", "#1A5276"),
        "Purple": ("#7D3C98", "#5B2C6F"),
        "Red": ("#C0392B", "#922B21"),
    }
    for name, (color, dark) in colors.items():
      style.configure(
          f"{name}.TButton",
          background=color,
          foreground="white",
          font=("Arial", 10, "bold"),
          padding=(10, 4),
      )
      style.map(
          f"{name}.TButton",
          background=[("pressed", dark), ("active", dark)],
          foreground=[("active", "white")],
      )
    style.configure("TButton", padding=(8, 4))

  def create_widgets(self):
    # 1. ÜST PANEL: Veri Çekme ve Filtreleme
    top_frame = tk.Frame(self.root, padx=10, pady=10)
    top_frame.pack(fill="x")

    ttk.Button(
        top_frame,
        text="Fetch Live Jobs",
        command=self.load_jobs,
        style="Green.TButton",
    ).pack(side="left", padx=(0, 5))

    ttk.Button(
        top_frame, text="Load CSV", command=self.load_csv
    ).pack(side="left", padx=(0, 15))

    tk.Label(top_frame, text="Search (Skill / City / Title):").pack(
        side="left"
    )
    self.search_var = tk.StringVar()
    tk.Entry(top_frame, textvariable=self.search_var, width=20).pack(
        side="left", padx=5
    )

    tk.Label(top_frame, text="Level:").pack(side="left", padx=(10, 0))
    self.level_var = tk.StringVar(value="All")
    level_box = ttk.Combobox(
        top_frame,
        textvariable=self.level_var,
        values=["All", "Intern", "Junior", "Mid-Level", "Senior"],
        state="readonly",
        width=11,
    )
    level_box.pack(side="left", padx=5)

    ttk.Button(top_frame, text="Filter", command=self.apply_filters, width=7).pack(
        side="left", padx=4
    )
    ttk.Button(top_frame, text="Reset", command=self.reset_filters, width=7).pack(
        side="left"
    )

    ttk.Button(
        top_frame,
        text="Clear All",
        command=self.clear_all,
        style="Red.TButton",
    ).pack(side="right")

    # 2. ORTA PANEL: İş İlanları Tablosu
    table_frame = tk.Frame(self.root, padx=10)
    table_frame.pack(fill="both", expand=True)

    columns = ("Title", "Company", "Location", "Level", "Skills", "Salary")
    self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

    widths = {
        "Title": 240,
        "Company": 150,
        "Location": 140,
        "Level": 90,
        "Skills": 240,
        "Salary": 95,
    }
    for col in columns:
      self.tree.heading(col, text=col, command=lambda c=col: self.sort_by_column(c))
      self.tree.column(col, width=widths[col], anchor="w")

    scrollbar = ttk.Scrollbar(
        table_frame, orient="vertical", command=self.tree.yview
    )
    self.tree.configure(yscrollcommand=scrollbar.set)

    self.tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    self.tree.bind("<Double-1>", self.open_job_url)

    # 3. ALT PANEL: Grafikler ve CSV Dışa Aktarma
    bottom_frame = tk.Frame(self.root, padx=10, pady=10)
    bottom_frame.pack(fill="x")

    ttk.Button(
        bottom_frame,
        text="Market Overview Graph",
        command=self.show_market_graph,
        style="Blue.TButton",
    ).pack(side="left", padx=(0, 20))

    tk.Label(bottom_frame, text="Select Tech:").pack(side="left")
    self.skill_var = tk.StringVar(value="Python")
    skill_box = ttk.Combobox(
        bottom_frame,
        textvariable=self.skill_var,
        values=[
            "Python", "JavaScript", "TypeScript", "React", "Node.js",
            "SQL", "PostgreSQL", "MongoDB", "Docker", "Kubernetes",
            "AWS", "Azure", "Linux", "Git", "Django", "Flask",
            "FastAPI", "Java", "C#", "C++", "Go", "AI",
        ],
        state="readonly",
        width=13,
    )
    skill_box.pack(side="left", padx=5)

    ttk.Button(
        bottom_frame,
        text="Companion Skills Graph",
        command=self.show_skill_graph,
        style="Purple.TButton",
    ).pack(side="left", padx=5)

    ttk.Button(
        bottom_frame, text="Export to CSV", command=self.export_csv
    ).pack(side="right")

    # DURUM ÇUBUĞU
    self.status_var = tk.StringVar(
        value="Ready. Click 'Fetch Live Jobs' or 'Load CSV' to start."
    )
    tk.Label(
        self.root, textvariable=self.status_var, anchor="w", relief="sunken", padx=8
    ).pack(fill="x")

  def load_jobs(self):
    self.status_var.set("Fetching live jobs, please wait...")
    self.root.update()

    try:
      jobs = JobScraper().scrape_all(pages=3)
    except Exception as e:
      messagebox.showerror("Error", f"Failed to fetch jobs:\n{e}")
      self.status_var.set("Error while fetching jobs.")
      return

    # İnternet yoksa ya da site cevap vermezse eldeki veriyi silme
    if not jobs:
      messagebox.showwarning(
          "Warning",
          "No live jobs could be fetched. Check your internet connection.\n"
          "The current data is kept.",
      )
      self.status_var.set(f"Live fetch failed. Showing {len(self.all_jobs)} jobs.")
      return

    self.all_jobs = jobs
    self.filtered_jobs = list(self.all_jobs)
    self.update_table(self.filtered_jobs)
    self.status_var.set(f"Loaded {len(self.all_jobs)} jobs successfully.")

  def load_csv(self, path=None):
    """Bir CSV dosyasından iş ilanlarını okur ve tabloya yükler."""
    if path is None:
      path = filedialog.askopenfilename(
          initialdir=BASE_DIR,
          filetypes=[("CSV Files", "*.csv")],
      )
      if not path:
        return

    try:
      with open(path, newline="", encoding="utf-8-sig") as f:
        jobs = [Job.from_row(row) for row in csv.DictReader(f)]
    except (OSError, csv.Error, ValueError) as e:
      messagebox.showerror("Error", f"Could not read the file:\n{e}")
      return

    jobs = [job for job in jobs if job.title]
    if not jobs:
      messagebox.showwarning("Warning", "No job rows found in this file.")
      return

    self.all_jobs = jobs
    self.filtered_jobs = list(jobs)
    self.update_table(self.filtered_jobs)
    self.status_var.set(f"Loaded {len(jobs)} jobs from {os.path.basename(path)}.")

  def update_table(self, job_list):
    for row in self.tree.get_children():
      self.tree.delete(row)

    for idx, job in enumerate(job_list):
      salary_text = job.salary_text()
      self.tree.insert(
          "",
          "end",
          values=(
              job.title,
              job.company,
              job.location,
              job.level,
              job.skills,
              salary_text,
          ),
      )

  def open_job_url(self,event):
    row_id = self.tree.identify_row(event.y)
    if not row_id:
      return

    idx = self.tree.index(row_id)
    job = self.filtered_jobs[idx]
    if job.url:
      webbrowser.open(job.url)
    else:
      messagebox.showinfo("Info", "No website link is available for this job listing.")

  def sort_by_column(self, col):
    if not self.filtered_jobs:
      return

    # Aynı başlığa tekrar basılırsa yönü tersine çevir (A-Z <-> Z-A)
    if self.sort_col == col:
      self.sort_reverse = not self.sort_reverse
    else:
      self.sort_col = col
      self.sort_reverse = False

    if col == "Salary":
      # Maaşı olanları sayısal sırala, boş ("-") olanları hep alta at
      with_salary = [j for j in self.filtered_jobs if j.salary is not None]
      no_salary = [j for j in self.filtered_jobs if j.salary is None]
      with_salary.sort(key=lambda j: j.salary, reverse=self.sort_reverse)
      self.filtered_jobs = with_salary + no_salary
    else:
      # Diğer tüm sütunları alfabetik sırala
      attr = col.lower()
      self.filtered_jobs.sort(
          key=lambda j: getattr(j, attr).lower(),
          reverse=self.sort_reverse,
      )

    # Hangi sütunun sıralı olduğunu göstermek için başlığa ok koy
    for c in self.tree["columns"]:
      arrow = ""
      if c == col:
        arrow = " ▼" if self.sort_reverse else " ▲"
      self.tree.heading(c, text=c + arrow)

    self.update_table(self.filtered_jobs)

  def apply_filters(self):
    if not self.all_jobs:
      messagebox.showwarning("Warning", "Please fetch jobs first.")
      return

    keyword = self.search_var.get().strip().lower()
    selected_level = self.level_var.get()

    results = []
    for job in self.all_jobs:
      if selected_level != "All" and job.level != selected_level:
        continue

      full_text = (
          f"{job.title} {job.company} {job.location} {job.skills}".lower()
      )
      if keyword and keyword not in full_text:
        continue

      results.append(job)

    self.filtered_jobs = results
    self.update_table(self.filtered_jobs)
    self.status_var.set(
        f"Showing {len(self.filtered_jobs)} of {len(self.all_jobs)} jobs."
    )

  def reset_filters(self):
    self.search_var.set("")
    self.level_var.set("All")
    self.filtered_jobs = list(self.all_jobs)
    self.update_table(self.filtered_jobs)
    self.status_var.set(f"Showing all {len(self.all_jobs)} jobs.")

  def clear_all(self):
    """Ekrandaki tabloyu, yüklü tüm verileri ve seçimleri tamamen sıfırlar."""
    self.all_jobs = []
    self.filtered_jobs = []
    self.search_var.set("")
    self.level_var.set("All")
    self.skill_var.set("Python")
    self.update_table([])
    self.status_var.set(
        "Cleared. Click 'Fetch Live Jobs' or 'Load CSV' to start."
    )

  def show_market_graph(self):
    if not self.all_jobs:
      messagebox.showwarning("Warning", "Please fetch jobs first.")
      return
    JobVisualizer(self.all_jobs).plot_market_trends()

  def show_skill_graph(self):
    if not self.all_jobs:
      messagebox.showwarning("Warning", "Please fetch jobs first.")
      return
    skill = self.skill_var.get()
    ok = JobVisualizer(self.all_jobs).plot_related_skills(skill)
    if not ok:
      messagebox.showinfo("Info", f"Not enough data found for '{skill}'.")

  def export_csv(self):
    if not self.filtered_jobs:
      messagebox.showwarning("Warning", "No jobs to export.")
      return

    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv", filetypes=[("CSV Files", "*.csv")]
    )
    if not file_path:
      return

    with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
      writer = csv.writer(f)
      writer.writerow(["Title", "Company", "Location", "Level", "Skills", "Salary"])

      for job in self.filtered_jobs:
        writer.writerow([
            job.title,
            job.company,
            job.location,
            job.level,
            job.skills,
            job.salary_text() if job.salary else "",
            job.url
        ])

    messagebox.showinfo("Saved", "Filtered jobs exported to CSV!")


if __name__ == "__main__":
  root = tk.Tk()
  app = JobApp(root)
  root.mainloop()
