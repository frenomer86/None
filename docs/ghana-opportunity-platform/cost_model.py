# $/MTok list prices (Claude API, Nov 2026 skill cache): input, output, cache_read
P = {"haiku": (0.10, 0.50, 0.01), "sonnet": (2.0, 10.0, 0.10), "opus": (4.0, 20.0, 0.20)}
def cost(model, n, tin, tout, cached_frac=0.0, batch=False):
    i, o, c = P[model]
    per = (tin*(1-cached_frac)*i + tin*cached_frac*c + tout*o) / 1e6
    if batch: per *= 0.5
    return n*per, per

rows = []
def add(name, *a, **k):
    tot, per = cost(*a, **k); rows.append((name, per, tot))

# Scenario: national scale, 100k monthly active users
add("A Doc ingestion/extraction (30k docs, Haiku, batch)", "haiku", 30000, 6000, 800, batch=True)
add("B Grant/tender/programme radar (5k listings, Haiku, batch)", "haiku", 5000, 3000, 1000, batch=True)
add("C1 District dossier refresh: research (783/mo, Sonnet)", "sonnet", 783, 400_000, 50_000, cached_frac=0.5)
add("C2 District dossier refresh: red-team review (783/mo, Opus)", "opus", 783, 60_000, 5_000)
add("D1 User Q&A simple (640k Qs, Haiku)", "haiku", 640_000, 6000, 500, cached_frac=0.66)
add("D2 User Q&A complex (160k Qs, Sonnet)", "sonnet", 160_000, 6000, 500, cached_frac=0.66)
add("E Translation of refreshed summaries (783x5 langs, Sonnet)", "sonnet", 783*5, 3000, 2000)
tot = 0
for n, per, t in rows:
    tot += t; print(f"{n:62s} per-unit ${per:8.4f}  month ${t:10,.0f}")
print(f"{'TOTAL':62s} {'':18s}  month ${tot:10,.0f}")

# The trap: per-user on-demand deep investigations for free users
_, deep = cost("sonnet", 1, 400_000, 50_000, cached_frac=0.5)
_, rev = cost("opus", 1, 60_000, 5_000)
print(f"\nOne deep investigation ~ ${deep+rev:.2f}")
for mau in (10_000, 100_000, 1_000_000):
    print(f"  if every one of {mau:>9,} MAU ran 1/month: ${mau*(deep+rev):>12,.0f}/month")
# Same Q&A volume all on Opus with no caching
_, qa_opus = cost("opus", 1, 6000, 500)
print(f"\nQ&A 800k questions all on Opus, uncached: ${800_000*qa_opus:,.0f}/month")
