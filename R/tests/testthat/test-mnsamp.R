# tests/testthat/test-mnsamp.R
# R 4.4.3-compatible testthat tests for mnsamp()
# Assumes: mnsamp(nsamps, mu, Sigma) returns a df x nsamps matrix (cols = samples)

library(testthat)
local_edition(3)

source(testthat::test_path("..", "..", "mnsamp.R"))
# ---- Helpers ----

# (1) Mean check via Mahalanobis/chi-square bound
expect_mean_close <- function(X, mu, Sigma, alpha = 1e-3) {
  df <- length(mu)
  n  <- ncol(X)
  m  <- rowMeans(X)
  D  <- m - mu
  stat  <- as.numeric(n * t(D) %*% solve(Sigma, D))
  bound <- qchisq(1 - alpha, df = df)

  # Keep it portable: no `info` arg; use a label
  expect_lt(
    stat, bound,
    label = sprintf("Mean stat=%.3f vs qchisq(1-%.3g, df=%d)=%.3f",
                    stat, alpha, df, bound)
  )
}

# (2) Covariance check using normal-theory Var(S_ij)
# cov() uses (n-1) denom; under MVN:
# Var(S_ij) = (sigma_ij^2 + sigma_ii*sigma_jj) / (n-1)
expect_cov_close <- function(X, Sigma, k_sd = 4) {
  df <- nrow(X); n <- ncol(X)
  S <- cov(t(X))  # rows=samples
  var_S <- matrix(0, df, df)
  for (i in seq_len(df)) {
    for (j in seq_len(df)) {
      var_S[i, j] <- (Sigma[i, j]^2 + Sigma[i, i] * Sigma[j, j]) / (n - 1)
    }
  }
  sd_S <- sqrt(var_S)
  tol  <- k_sd * sd_S
  diff <- S - Sigma

  ok <- all(abs(diff) <= (tol + 1e-12))
  expect_true(ok, label = sprintf("max |Δ| = %.3g (allowed ≤ %g·sd)",
                                  max(abs(diff)), k_sd))
}

# ---- Tests ----

test_that("mnsamp: dimensions 1, 2, 3 have correct shape and moments", {
  set.seed(42)

  cases <- list(
    list(mu = 0,
         Sigma = matrix(1, 1, 1),
         nsamps = 4000),

    list(mu = c(0.5, -1.2),
         Sigma = matrix(c(1.0, 0.5,
                          0.5, 2.0), 2, 2, byrow = TRUE),
         nsamps = 5000),

    list(mu = c(1, -2, 0.3),
         Sigma = matrix(c( 1.0,  0.3, -0.2,
                           0.3,  2.5,  0.4,
                          -0.2,  0.4,  1.8), 3, 3, byrow = TRUE),
         nsamps = 6000)
  )

  for (case in cases) {
    mu     <- case$mu
    Sigma  <- case$Sigma
    nsamps <- case$nsamps
    df     <- length(mu)

    X <- mnsamp(nsamps, mu, Sigma)  # df x nsamps

    # 1) shape
    expect_equal(dim(X), c(df, nsamps))

    # 2) mean (χ² bound)
    expect_mean_close(X, mu, Sigma, alpha = 1e-3)

    # 3) covariance (elementwise k·sd bound)
    expect_cov_close(X, Sigma, k_sd = 4)
  }
})
# tests/testthat/test-mnprobln.R
library(testthat)
local_edition(3)

# If you're not sourcing from a helper, uncomment this line:
# source(testthat::test_path("..", "..", "mnsamp.R"))
# source(testthat::test_path("..", "..", "mnprobln.R"))

# Helper: constant term C = (df/2) log(2π) + (1/2) log|Sigma|
const_term <- function(Sigma) {
  L <- t(chol(Sigma))                 # lower Cholesky
  (nrow(Sigma) / 2) * log(2 * pi) + sum(log(diag(L)))
}

# Tolerance helper: expect mean within k standard errors
expect_mean_within_se <- function(xbar, mu, se, k = 5, label = NULL) {
  expect_lt(abs(xbar - mu), k * se, label = if (is.null(label)) "" else label)
}

test_that("mnprobln: length and moment checks in 1, 2, 3 dimensions", {
  set.seed(123)

  cases <- list(
    list(mu = 0,
         Sigma = matrix(1, 1, 1),
         nsamps = 20000),

    list(mu = c(0.5, -1.2),
         Sigma = matrix(c(1.0, 0.5,
                          0.5, 2.0), 2, 2, byrow = TRUE),
         nsamps = 30000),

    list(mu = c(1, -2, 0.3),
         Sigma = matrix(c( 1.0,  0.3, -0.2,
                           0.3,  2.5,  0.4,
                          -0.2,  0.4,  1.8), 3, 3, byrow = TRUE),
         nsamps = 40000)
  )

  for (case in cases) {
    mu     <- case$mu
    Sigma  <- case$Sigma
    n      <- case$nsamps
    df     <- length(mu)

    X <- mnsamp(n, mu, Sigma)       # df x n
    y <- mnprobln(X, mu, Sigma)     # length n

    # 1) output length
    expect_equal(length(y), n)

    # 2) mean(Y) ≈ -C - df/2, SE = sqrt(Var(Y)/n) = sqrt(df/(2n))
    C   <- const_term(Sigma)
    EY  <- -C - df / 2
    VarY <- df / 2
    SEY  <- sqrt(VarY / n)
    ybar <- mean(y)

    expect_mean_within_se(
      xbar = ybar, mu = EY, se = SEY, k = 5,
      label = sprintf("mean logpdf: df=%d, n=%d", df, n)
    )

    # 3) Var(Y) ≈ df/2 within a relative tolerance that shrinks with n
    # Use a 5-sigma rule on variance via chi-square approximation
    # (n-1) * s2 / VarY ~ χ²_{n-1}
    s2 <- var(y)
    chi_stat <- (n - 1) * s2 / VarY
    # Expect the χ² stat to lie within a wide central band; a simple check:
    # z-score of (s2 - VarY) using Var(s2) ≈ 2*VarY^2/(n-1) for normal Y
    z_var <- (s2 - VarY) / sqrt(2 * VarY^2 / (n - 1))
    expect_lt(abs(z_var), 5, label = "variance(logpdf) within 5σ")

    # 4) Induced R^2 moments via y: r2 = -2 * (y + C)
    r2 <- -2 * (y + C)
    # E[R^2] = df, Var(R^2) = 2 df  -> check mean within 5 SE, variance 5σ
    r2_bar <- mean(r2)
    r2_se  <- sqrt((2 * df) / n)    # SE of r2 mean
    expect_mean_within_se(
      xbar = r2_bar, mu = df, se = r2_se, k = 5,
      label = sprintf("mean r^2: df=%d, n=%d", df, n)
    )

    s2_r2 <- var(r2)
    z_var_r2 <- (s2_r2 - 2 * df) / sqrt(2 * (2 * df)^2 / (n - 1))
    expect_lt(abs(z_var_r2), 5, label = "variance(r^2) within 5σ")
  }
})

test_that("mnprobln: accepts vector or transposed matrix", {
  set.seed(7)
  mu    <- c(0, 1)
  Sigma <- matrix(c(2, 0.3, 0.3, 1.5), 2, 2)
  n     <- 1000

  X <- mnsamp(n, mu, Sigma)       # 2 x n
  y1 <- mnprobln(X, mu, Sigma)    # length n
  y2 <- mnprobln(t(X), mu, Sigma) # same values
  expect_equal(y1, y2)

  xv <- X[, 1L]                   # a single vector
  yv <- mnprobln(xv, mu, Sigma)   # scalar
  expect_equal(length(yv), 1L)
})
