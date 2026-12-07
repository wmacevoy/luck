# tests/testthat/test-mnprobln.R
library(testthat)
local_edition(3)

source(testthat::test_path("..", "..", "mnprobln.R"))
source(testthat::test_path("..", "..", "mnsamp.R"))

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
