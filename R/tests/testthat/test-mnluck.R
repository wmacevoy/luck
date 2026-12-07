# tests/testthat/test-mnluck.R
library(testthat)
local_edition(3)

# If not using a helper, uncomment these two lines:
source(testthat::test_path("..", "..", "mnsamp.R"))
source(testthat::test_path("..", "..", "zluck.R"))
source(testthat::test_path("..", "..", "mnluck.R"))

empirical_ks_D <- function(u) {
  # u in [0,1]
  u <- sort(u)
  n <- length(u)
  # One-sided diffs at order stats vs their expected positions
  # F_n(u_(i)) = i/n; Uniform CDF at u_(i) = u_(i)
  D_plus  <- max((seq_len(n) / n) - u)
  D_minus <- max(u - ((seq_len(n) - 1) / n))
  max(D_plus, D_minus)
}

expect_uniform <- function(u, eps = 0.02, k_se = 6, label = "") {
  n <- length(u)
  # Range
  expect_true(all(u >= 0 & u <= 1), label = paste(label, "values must lie in [0,1]"))

  # Mean within k standard errors of 1/2
  se_mean <- sqrt(1 / (12 * n))
  expect_lt(abs(mean(u) - 0.5), k_se * se_mean,
            label = paste(label, sprintf("mean within %g SE", k_se)))

  # KS sup distance within eps (DKW: P(D_n > eps) <= 2 exp(-2 n eps^2))
  Dn <- empirical_ks_D(u)
  expect_lt(Dn, eps, label = paste(label, sprintf("KS D_n < %.3f (got %.3f)", eps, Dn)))
}

test_that("mnluck: L and U are ~Uniform(0,1) in df=1,2,3", {
  set.seed(20250912)

  cases <- list(
    list(mu = 0,
         Sigma = matrix(1, 1, 1),
         nsamps = 30000,   # keep fast & tight
         eps = 0.02, k_se = 6),

    list(mu = c(0.5, -1.2),
         Sigma = matrix(c(1.0, 0.5,
                          0.5, 2.0), 2, 2, byrow = TRUE),
         nsamps = 30000,
         eps = 0.02, k_se = 6),

    list(mu = c(1, -2, 0.3),
         Sigma = matrix(c( 1.0,  0.3, -0.2,
                           0.3,  2.5,  0.4,
                          -0.2,  0.4,  1.8), 3, 3, byrow = TRUE),
         nsamps = 30000,
         eps = 0.02, k_se = 6)
  )

  for (case in cases) {
    mu     <- case$mu
    Sigma  <- case$Sigma
    n      <- case$nsamps
    eps    <- case$eps
    k_se   <- case$k_se
    df     <- length(mu)

    X <- mnsamp(n, mu, Sigma)        # df x n
    lu <- mnluck(X, mu, Sigma)
    L  <- lu$L
    U  <- lu$U

    # Basic shapes/ranges
    expect_equal(length(L), n)
    expect_equal(length(U), n)

    # Uniformity checks (L)
    expect_uniform(L, eps = eps, k_se = k_se, label = sprintf("df=%d L:", df))

    # Uniformity checks (U). Redundant but good sanity.
    expect_uniform(U, eps = eps, k_se = k_se, label = sprintf("df=%d U:", df))

    # Symmetry: U == 1 - L numerically
    expect_equal(U, 1 - L, tolerance = 1e-15)
  }
})
