# climate_luck.R -- Foster-Stuart records statistic and Monte-Carlo luck.
#
# Under H0 (the years' T's exchangeable, no two alike), the indicator m_y that
# year y is a new running max is Bernoulli(1/y), and the m_y are independent
# across y.  We score an observed sequence by binom-luck (Monte Carlo over
# the H0 product distribution), translate each site's luck exactly into the
# radius of an equivalent normal outcome, and combine sites by the book's
# rule (normal.tex, eq:zl-combine-n): radii add in quadrature.
#
# Public:
#   record_vector(t)              -- m_y indicator vector for new running maxes
#   log_p_h0(m)                   -- log P(m | H0)
#   records_luck(t, nsim, seed)   -- two-sided binom-luck via MC
#   luck_to_radius(L, U, df, floor) -- per-site luck -> exact equivalent radius
#   combine_radii(r, df)          -- book combination, exact chi^2 read-out

record_vector <- function(t) {
  N <- length(t)
  m <- integer(N); m[1] <- 1L
  rmax <- t[1]
  for (y in 2:N) if (t[y] > rmax) { m[y] <- 1L; rmax <- t[y] }
  m
}

log_p_h0 <- function(m) {
  y <- seq_along(m); p <- 1 / y
  log_p <- log(p)              # log P(m_y=1) = -log(y); 0 at y=1
  log_q <- log1p(-p)           # log P(m_y=0) = log(1 - 1/y); -Inf at y=1
  log_q[1] <- 0                # m_1 always 1 -> q-term contributes 0
  sum(m * log_p + (1 - m) * log_q)
}

records_luck <- function(t, nsim = 1e5, seed = 1) {
  set.seed(seed)
  N <- length(t)
  m_obs  <- record_vector(t)
  lp_obs <- log_p_h0(m_obs)
  y <- seq_len(N); p <- 1 / y
  log_p <- log(p)
  log_q <- log1p(-p);  log_q[1] <- 0
  greater <- 0; equal <- 0; less <- 0
  for (s in 1:nsim) {
    M  <- as.integer(runif(N) < p)
    lp <- sum(M * log_p + (1 - M) * log_q)
    if      (lp <  lp_obs) less    <- less    + 1
    else if (lp == lp_obs) equal   <- equal   + 1
    else                   greater <- greater + 1
  }
  
  if (equal < nsim*exp(lp_obs)) {
    equal <- nsim*exp(lp_obs)
  }
  L <- (greater + 0.5 * equal) / nsim
  U <- (less    + 0.5 * equal) / nsim
  list(N = N, m_obs = m_obs, lp_obs = lp_obs, luck = L, unluck = U)
}

# A df-dimensional normal outcome at radius r has luck L = F_chi2_df(r^2)
# (normal.tex), so the exact equivalent radius of a luck L is
# r = sqrt(qchisq(L, df)).  An unlucky site (L near 0) gets r near 0 and pulls
# a combination back toward typical; a lucky one gets a large r.  Very lucky
# sites are inverted from the upper tail U so r survives deep in the tail.
# `floor` clamps L,U away from {0,1} at MC resolution, so saturated sites get
# a finite (conservative) radius.
luck_to_radius <- function(L, U, df = 1, floor = 5e-7) {
  L <- pmin(pmax(L, floor), 1 - floor)
  U <- pmin(pmax(U, floor), 1 - floor)
  ifelse(L <= U,
         sqrt(qchisq(L, df)),
         sqrt(qchisq(U, df, lower.tail = FALSE)))
}

# The book's combination of independent experiments (normal.tex,
# eq:zl-combine-n): radii add in quadrature and degrees of freedom add.
# The read-out is exact, L = F_chi2_df(R^2), in logs so the deep tail
# survives; z_L = R - sqrt(df - 1/2) is reported as the book defines it.
combine_radii <- function(r, df) {
  R2 <- sum(r^2); D <- sum(df)
  log_L <- pchisq(R2, D, log.p = TRUE)
  log_U <- pchisq(R2, D, lower.tail = FALSE, log.p = TRUE)
  list(R = sqrt(R2), df = D, z_L = sqrt(R2) - sqrt(D - 1/2),
       L = exp(log_L), U = exp(log_U),
       log_L = log_L, log_U = log_U, C = (log_L - log_U) / log(2))
}
