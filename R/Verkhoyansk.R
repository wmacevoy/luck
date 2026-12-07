#!/usr/bin/env Rscript
# Foster-Stuart records luck at rural stations.
#
# For each year y, let m(y) = 1 iff T(y) > max(T(1..y-1)) -- a new running max.
# Under H0 (stationary climate, T's exchangeable), the m(y) are independent
# Bernoulli(1/y).  So the joint H0 probability of an observed pattern is
#
#   P(m | H0) = prod_y  (1/y)^m(y) * (1-1/y)^(1-m(y))
#
# We measure "luck" of the observed pattern by the binom-luck definition
#   L = P_H0( P(M | H0) > P(m_obs | H0) ) + (1/2) P_H0( P(M | H0) = P(m_obs | H0) )
# estimated by Monte Carlo over M ~ H0.
#
# L close to 1  ==>  observed pattern is rare under H0  ==>  evidence of trend.

# Smoke test: replace each station's annual TMAX series with uniform random
# noise of the same length.  Under H0 this should produce L_per_site that are
# uniform on [0,1], z_L's that look like N(0, 1/2), and an accumulated luck
# near the middle (no statistical significance).
SMOKE_TEST <- FALSE

# Sample size for Monte Carlo estimation of luck.  1e5 gives ~0.001 resolution on L, which is good enough for this example.
MC_SIMS <- 1e6

# Pre-registered station selection (no cherry-picking).
#
# We take every Kth GSN-flagged station from the GHCN-Daily station list,
# in the file's natural order (which is alphabetical by station ID, hence
# country-grouped — but the stride samples across that ordering).
# GSN = Global Surface Network: WMO-designated benchmark climate stations,
# selected for global geographic coverage and rural / non-urban siting.
# 991 GSN stations exist; stride 10 gives ~99 candidates.  Stations whose
# .dly file 404s or fails the >=30-complete-year QC are skipped.
GSN_STATIONS_FILE <- "data/ghcnd-stations.txt"
GSN_STRIDE        <- 10

load_gsn_stations <- function(file, stride) {
  if (!file.exists(file)) {
    url <- "https://www.ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-stations.txt"
    download.file(url, file, mode = "wb", quiet = TRUE)
  }
  lines  <- readLines(file)
  is_gsn <- substr(lines, 73, 75) == "GSN"
  hits   <- which(is_gsn)
  picks  <- hits[seq(1, length(hits), by = stride)]
  ids    <- substr(lines[picks], 1, 11)
  names  <- trimws(substr(lines[picks], 42, 71))
  Map(function(i, n) list(name = n, id = i), ids, names)
}

stations <- load_gsn_stations(GSN_STATIONS_FILE, GSN_STRIDE)
cat(sprintf("Pre-registered selection: every %dth GSN station -> %d candidates\n\n",
            GSN_STRIDE, length(stations)))

dir.create("data", showWarnings = FALSE)

# bring in luck primitives (normalluck = framework normal-shell approximation)
source("zluck.R")
source("normalluck.R")

parse_dly <- function(path) {
  lines <- readLines(path)
  if (length(lines) == 0) return(NULL)
  year    <- as.integer(substr(lines, 12, 15))
  month   <- as.integer(substr(lines, 16, 17))
  element <- substr(lines, 18, 21)
  vals <- matrix(NA_real_, nrow = length(lines), ncol = 31)
  for (d in 1:31) {
    s <- 22 + (d - 1) * 8
    v <- as.integer(substr(lines, s, s + 4))
    v[v == -9999] <- NA
    vals[, d] <- v / 10
  }
  list(year = year, month = month, element = element, vals = vals)
}

fetch <- function(id) {
  cache <- file.path("data", sprintf("%s.dly", id))
  if (!file.exists(cache)) {
    url <- sprintf("https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/%s.dly", id)
    tryCatch(download.file(url, cache, mode = "wb", quiet = TRUE),
             error = function(e) { unlink(cache); NULL })
  }
  if (file.exists(cache) && file.size(cache) > 0) cache else NULL
}

# Annual mean of monthly TMAX (universal across stations); QC: 12 months,
# >= 20 valid daily TMAX per month.
annual_tmax <- function(dly) {
  keep <- dly$element == "TMAX"
  if (!any(keep)) return(NULL)
  yr <- dly$year[keep]; mo <- dly$month[keep]; v <- dly$vals[keep, , drop = FALSE]
  mm <- rowMeans(v, na.rm = TRUE); nn <- rowSums(!is.na(v))
  mm[nn < 20] <- NA
  years <- sort(unique(yr))
  ann <- sapply(years, function(y) {
    rows <- which(yr == y)
    if (length(rows) < 12) return(NA_real_)
    mns <- tapply(mm[rows], mo[rows], mean)
    if (length(mns) < 12 || any(is.na(mns))) return(NA_real_)
    mean(mns)
  })
  data.frame(year = years, t = ann)[!is.na(ann), ]
}

# Foster-Stuart record vector: m[y] = 1 iff t[y] > max(t[1..y-1]).
# m[1] is always 1 by convention (T(1) is the max of {T(1)}).
record_vector <- function(t) {
  N <- length(t)
  m <- integer(N); m[1] <- 1L
  rmax <- t[1]
  for (y in 2:N) if (t[y] > rmax) { m[y] <- 1L; rmax <- t[y] }
  m
}

# log P(m | H0): sum_y [ m_y log(1/y) + (1-m_y) log((y-1)/y) ]
# y=1 contributes 0 regardless of m_1 since (1/1)^1 * (0/1)^0 = 1.
log_p_h0 <- function(m) {
  y <- seq_along(m); p <- 1 / y
  log_p <- log(p)              # log P(m_y=1) = -log(y); 0 at y=1
  log_q <- log1p(-p)           # log P(m_y=0) = log(1 - 1/y); -Inf at y=1
  log_q[1] <- 0                # m_1 always 1 -> q-term contributes 0
  sum(m * log_p + (1 - m) * log_q)
}

# Convert two-sided luck (L = mass above, U = mass below) to the framework
# z_L per normal.tex equation L_N = (1/2)(1 + erf(z_L)), i.e.
#   z_L = qnorm(L)/sqrt(2) = -qnorm(U)/sqrt(2)
# Use whichever of L, U is smaller for numerical precision.
# `floor` clamps L,U away from {0,1} (Laplace correction at MC resolution),
# so saturated sites (greater=0 or less=0 in MC) get a finite |z_L|.
luck_to_z <- function(L, U, floor = 0.5 / MC_SIMS) {
  L <- pmin(pmax(L, floor), 1 - floor)
  U <- pmin(pmax(U, floor), 1 - floor)
  z <- numeric(length(L))
  small_L <- L <= U
  z[ small_L] <-  qnorm(L[ small_L])
  z[!small_L] <- -qnorm(U[!small_L])
  z / sqrt(2)
}

records_luck <- function(t, nsim = MC_SIMS, seed = 1) {
  set.seed(seed)
  N <- length(t)
  m_obs <- record_vector(t)
  lp_obs <- log_p_h0(m_obs)

  y <- seq_len(N); p <- 1 / y
  log_p <- log(p)              # log P(m_y = 1) = -log(y)
  log_q <- log1p(-p)           # log P(m_y = 0) = log(1 - 1/y); -Inf at y=1
  log_q[1] <- 0                # m_1 is always 1 by convention; never hit q-case

  greater <- 0; equal <- 0; less <- 0;       # two-sided luck (rarity of pattern)
  for (s in 1:nsim) {
    M <- as.integer(runif(N) < p)
    lp <- sum(M * log_p + (1 - M) * log_q)
    if (lp < lp_obs) less <- less + 1
    else if (lp == lp_obs) equal <- equal + 1
    else greater <- greater + 1
  }
  L <- (greater + 0.5 * equal) / nsim
  U <- (less + 0.5 * equal) / nsim
  list(N = N,m_obs = m_obs,lp_obs = lp_obs,luck = L, unluck = U)
}

cat(sprintf("Foster-Stuart records luck (Monte Carlo, %d sims).\n", MC_SIMS))
cat("Luck near 1 = observed pattern much rarer than typical under H0.\n")
if (SMOKE_TEST) cat(">>> SMOKE TEST mode: real data replaced with uniform noise <<<\n")
cat("\n")

site_results <- list()
for (s in stations) {
  cat(sprintf("=== %s [%s] ===\n", s$name, s$id))
  path <- fetch(s$id);   if (is.null(path)) { cat("  download failed\n\n"); next }
  dly  <- parse_dly(path); if (is.null(dly)) { cat("  parse failed\n\n");   next }
  ann  <- annual_tmax(dly)
  if (is.null(ann) || nrow(ann) < 30) {
    cat(sprintf("  only %d complete years -- skipping\n\n",
                if (is.null(ann)) 0 else nrow(ann))); next
  }
  cat(sprintf("  %d complete years (%d-%d)\n",
              nrow(ann), min(ann$year), max(ann$year)))

  if (SMOKE_TEST) {
    set.seed(42 + length(site_results))     # different stream per station
    ann$t <- runif(nrow(ann))
    cat("  [SMOKE TEST: data replaced with uniform random]\n")
  }

  r <- records_luck(ann$t)
  m <- r$m_obs
  L <- r$luck
  U <- r$unluck
  z_L <- luck_to_z(L, U)
  C <- log2(L / U)  # log-odds of chi^2 luck vs unluck

  cat(sprintf("  L = %.4f z_L = %+.3f C = %+.2f\n", L, z_L, C))
  cat(sprintf("  record years: %s\n", paste(ann$year[m == 1], collapse = " ")))
  cat("\n")

  site_results[[length(site_results) + 1]] <- 
    list(name = s$name, L = r$luck, z_L = z_L)
}

# ---- accumulate across sites ----
if (length(site_results) >= 2) {
  N <- length(site_results)
  zLs   <- sapply(site_results, `[[`, "z_L")
  nl <- normalluck(zLs, mu = rep(0, N), Sigma = 0.5 * diag(N))
  # Compute C = log2(L/U) in log-space so it stays accurate when L ~ 1.
  C <- (nl$log_L - nl$log_U) / log(2)

  cat("---- accumulated across sites ----\n")
  cat(sprintf("N sites = %d   z_L combined = %+.3f  (df = %d)\n",
              N, nl$zl, nl$df))
  cat(sprintf("L_total = %.6f  U_total = %.3g   C_total = %+.2f\n",
              nl$L, nl$U, C))
}
