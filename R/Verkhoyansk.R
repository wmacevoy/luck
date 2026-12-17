#!/usr/bin/env Rscript
# Verkhoyansk.R -- the single-station reading of wild/climate.tex, "One station".
#
# Records luck of the annual mean daily maximum at Verkhoyansk, Siberia
# (GHCN-Daily RSM00024266), under the model that the years are exchangeable.
# Uses the same data rules and luck as climate.R (climate_data.R,
# climate_luck.R); one station, so nothing is combined.
#
#   Rscript Verkhoyansk.R > Verkhoyansk.out
#
# The station file is fetched into data/ on first use (data/ is not tracked).

source("climate_data.R")
source("climate_luck.R")

ID      <- "RSM00024266"
MC_SIMS <- 1e6          # as climate.R: resolves L to about 5e-7

path <- fetch_dly(ID)
if (is.null(path)) stop("could not read or fetch data/", ID, ".dly")
ann <- annual_tmax(parse_dly(path))

r <- records_luck(ann$t, nsim = MC_SIMS, seed = 1)
C <- log2(r$luck / r$unluck)
N <- nrow(ann)

cat(sprintf("Verkhoyansk [%s]: records luck, %g simulations, seed 1\n", ID, MC_SIMS))
cat(sprintf("complete years: %d (%d-%d)\n", N, min(ann$year), max(ann$year)))
cat(sprintf("record years: %s\n", paste(ann$year[r$m_obs == 1], collapse = " ")))
cat(sprintf("records: %d observed, %.2f expected (1 + 1/2 + ... + 1/%d)\n",
            sum(r$m_obs), sum(1 / seq_len(N)), N))
cat(sprintf("annual mean daily maximum: standard deviation %.2f C\n", sd(ann$t)))
cat(sprintf("L = %.4f   U = %.4f   C = %+.2f   d_f = 1\n", r$luck, r$unluck, C))
