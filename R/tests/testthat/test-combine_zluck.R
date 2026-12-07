# tests/testthat/test-zluck-combine.R
library(testthat)
local_edition(3)

# If not using a helper, uncomment:
source(testthat::test_path("..","..","mnsamp.R"))
source(testthat::test_path("..","..","zluck.R"))
source(testthat::test_path("..","..","combine_zluck.R"))

# tiny block-diag helper (base R, no packages)
block_diag <- function(...) {
  mats <- list(...)
  dims <- vapply(mats, nrow, 1L)
  D <- sum(dims)
  out <- matrix(0, D, D)
  idx <- 0L
  for (M in mats) {
    d <- nrow(M)
    out[(idx+1):(idx+d), (idx+1):(idx+d)] <- M
    idx <- idx + d
  }
  out
}

test_that("zluck on block-diagonal 3+2+1 equals combined zluck", {
  set.seed(20250912)

  # --- Define blocks (positive-definite) ---
  # 3D block
  L3 <- matrix(c(1.2, 0,   0,
                 0.3, 1.1, 0,
                 -0.2,0.4, 1.3), 3, 3, byrow = TRUE)
  S3 <- L3 %*% t(L3)
  m3 <- c(0.5, -1.0, 0.2)

  # 2D block
  L2 <- matrix(c(1.0, 0,
                 0.6, 1.4), 2, 2, byrow = TRUE)
  S2 <- L2 %*% t(L2)
  m2 <- c(-0.7, 0.9)

  # 1D block
  S1 <- matrix(1.7, 1, 1)
  m1 <- 0.3

  # Full 6D mean and covariance (block diagonal, no cross terms)
  mu_full <- c(m3, m2, m1)
  S_full  <- block_diag(S3, S2, S1)

  df3 <- 3L; df2 <- 2L; df1 <- 1L
  df_full <- df3 + df2 + df1

  # --- Sample and compare ---
  nsamps <- 5000
  Xfull  <- mnsamp(nsamps, mu_full, S_full)  # 6 x n

  # Split into blocks
  X3 <- Xfull[1:3, , drop = FALSE]
  X2 <- Xfull[4:5, , drop = FALSE]
  X1 <- Xfull[6,   , drop = FALSE]

  # zluck per block (vectors length n)
  z3 <- zluck(X3, m3, S3)$zl
  z2 <- zluck(X2, m2, S2)$zl
  z1 <- zluck(X1, m1, S1)$zl

  # Combine (all trials share df within each block)
  z_comb <- vapply(seq_len(nsamps), function(j) {
    combine_zluck(c(z3[j], z2[j], z1[j]), df = c(df3, df2, df1))$zl
  }, numeric(1))

  # zluck on the full space
  z_full <- zluck(Xfull, mu_full, S_full)$zl

  # They should match to numerical tolerance
  expect_equal(z_full, z_comb, tolerance = 1e-10)
})
