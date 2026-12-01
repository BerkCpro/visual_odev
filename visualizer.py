import matplotlib.pyplot as plt
import pandas as pd


class JobVisualizer:

  def __init__(self, jobs):
    self.jobs = jobs
    self.df = pd.DataFrame([j.to_dict() for j in jobs])

  def plot_market_trends(self):
    if self.df.empty:
      print("Grafik için veri bulunamadı.")
      return False

    # 1. En çok istenen teknolojiler
    all_skills = self.df["Skills"].str.split(", ").explode()
    all_skills = all_skills[all_skills != "General"]
    top_skills = all_skills.value_counts().head(10).sort_values()

    # 2. En çok ilan olan konumlar
    locations = self.df["Location"]
    locations = locations[locations != "Not specified"]
    locations = locations.str.replace(r"\s*\(Remote\)", "", regex=True)
    top_locations = locations.value_counts().head(8).sort_values()

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    fig.suptitle(
        f"Software Job Market Overview ({len(self.df)} Jobs)",
        fontsize=13,
        fontweight="bold",
    )

    axes[0].barh(top_skills.index, top_skills.values, color="#3498DB")
    axes[0].set_title("Top 10 Most Requested Technologies")
    axes[0].set_xlabel("Number of Job Listings")

    axes[1].barh(top_locations.index, top_locations.values, color="#E67E22")
    axes[1].set_title("Top Locations")
    axes[1].set_xlabel("Number of Job Listings")

    plt.tight_layout()
    plt.show()
    return True

  def plot_related_skills(self, selected_skill):
    if self.df.empty:
      print("Grafik için veri bulunamadı.")
      return False

    target = selected_skill.strip().lower()
    matched_jobs = 0
    related_counts = {}

    for skills_text in self.df["Skills"]:
      skill_list = skills_text.split(", ")
      lower_list = [s.lower() for s in skill_list]

      if target in lower_list:
        matched_jobs += 1
        for s in skill_list:
          if s.lower() != target and s != "General":
            related_counts[s] = related_counts.get(s, 0) + 1

    if matched_jobs == 0 or not related_counts:
      print(f"'{selected_skill}' için yeterli yan beceri verisi bulunamadı.")
      return False

    top_related = sorted(
        related_counts.items(), key=lambda x: x[1], reverse=True
    )[:7]
    names = [item[0] for item in top_related]
    counts = [item[1] for item in top_related]

    plt.figure(figsize=(8, 5))
    plt.bar(names, counts, color="#9B59B6", width=0.5)

    for i, val in enumerate(counts):
      plt.text(i, val + 0.5, str(val), ha="center", fontweight="bold")

    plt.ylim(0, max(counts) * 1.15)
    plt.ylabel("Number of Co-occurring Jobs")
    plt.title(
        f"Most Requested Companion Skills with {selected_skill}"
        f" ({matched_jobs} Jobs)"
    )
    plt.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.show()
    return True


if __name__ == "__main__":
  from webscrap import JobScraper

  jobs = JobScraper().scrape_all(pages=2)
  viz = JobVisualizer(jobs)
  viz.plot_market_trends()
  viz.plot_related_skills("Python")