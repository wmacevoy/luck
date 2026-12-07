#!/usr/bin/env Rscript
# climate.R -- driver for the records-luck climate-change vignette.
#
# Reads a pre-registered list of GHCN-Daily GSN-flagged stations, runs a
# Foster-Stuart records test at each, translates each site's luck exactly into
# an equivalent normal radius, and combines sites by the book's rule
# (normal.tex, eq:zl-combine-n) with an exact chi^2 read-out.  Smoke test mode
# replaces the temperature data with uniform noise on the same QC-passing
# year ranges.
#
#   Rscript climate.R            # real data -> climate.out, climate_sites.csv
#   Rscript climate.R --smoke    # smoke test -> climate-smoke.out, ...

source("climate_data.R")
source("climate_luck.R")

# ---- configuration ----
SMOKE_TEST <- "--smoke" %in% commandArgs(trailingOnly = TRUE)  # uniform noise instead of data
MC_SIMS    <- 1e6       # MC resolution; 1e6 -> floor 5e-7, |z_L| capped at ~3.5
GSN_STRIDE <- 10        # every Kth GSN station; 10 -> ~99 candidates from 991
MIN_YEARS  <- 30        # QC: drop stations with fewer complete annual TMAX years

# ---- pre-registered station list ----
stations <- load_gsn_stations(stride = GSN_STRIDE)
cat(sprintf("Pre-registered selection: every %dth GSN station -> %d candidates\n",
            GSN_STRIDE, length(stations)))
cat(sprintf("Foster-Stuart records luck (Monte Carlo, %g sims).\n", MC_SIMS))
cat("Luck near 1 = observed pattern much rarer than typical under H0.\n")
if (SMOKE_TEST) cat(">>> SMOKE TEST mode: real data replaced with uniform noise <<<\n")
cat("\n")

# ---- per-site loop ----
site_results <- list()
for (s in stations) {
  cat(sprintf("=== %s [%s] ===\n", s$name, s$id))
  path <- fetch_dly(s$id);   if (is.null(path)) { cat("  download failed\n\n"); next }
  dly  <- parse_dly(path);   if (is.null(dly))  { cat("  parse failed\n\n");   next }
  ann  <- annual_tmax(dly)
  if (is.null(ann) || nrow(ann) < MIN_YEARS) {
    cat(sprintf("  only %d complete years -- skipping\n\n",
                if (is.null(ann)) 0 else nrow(ann))); next
  }
  cat(sprintf("  %d complete years (%d-%d)\n",
              nrow(ann), min(ann$year), max(ann$year)))

  if (SMOKE_TEST) {
    set.seed(42 + length(site_results))
    ann$t <- runif(nrow(ann))
    cat("  [SMOKE TEST: data replaced with uniform random]\n")
  }

  r   <- records_luck(ann$t, nsim = MC_SIMS)
  rad <- luck_to_radius(r$luck, r$unluck, df = 1, floor = 0.5 / MC_SIMS)
  z_L <- rad - sqrt(1/2)                 # normal.tex z_L, df = 1
  C   <- log2(r$luck / r$unluck)

  cat(sprintf("  L = %.6f  r = %.3f  z_L = %+.3f  C = %+.2f  records = %d\n",
              r$luck, rad, z_L, C, sum(r$m_obs)))
  cat(sprintf("  record years: %s\n",
              paste(ann$year[r$m_obs == 1], collapse = " ")))
  cat("\n")

  site_results[[length(site_results) + 1]] <-
    data.frame(id = s$id, name = s$name, first = min(ann$year),
               last = max(ann$year), years = nrow(ann), records = sum(r$m_obs),
               expected = sum(1 / seq_len(nrow(ann))),
               L = r$luck, U = r$unluck, r = rad, z_L = z_L, C = C)
}
sites <- do.call(rbind, site_results)
write.csv(sites, if (SMOKE_TEST) "climate-smoke_sites.csv" else "climate_sites.csv",
          row.names = FALSE)

# ---- accumulator: the book's combination across sites ----
if (!is.null(sites) && nrow(sites) >= 2) {
  tot <- combine_radii(sites$r, df = rep(1, nrow(sites)))
  cat("---- accumulated across sites (normal.tex eq:zl-combine-n, exact) ----\n")
  cat(sprintf("N sites = %d   R = %.3f   z_L = %+.3f  (df = %d)\n",
              nrow(sites), tot$R, tot$z_L, tot$df))
  cat(sprintf("log L_total = %.6g   log U_total = %.6g   C_total = %+.2f\n",
              tot$log_L, tot$log_U, tot$C))
  cat(sprintf("sites lucky (C > 0): %d   unlucky (C < 0): %d\n",
              sum(sites$C > 0), sum(sites$C < 0)))
}
