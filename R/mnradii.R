# Given X (df x n), reference (mu,Sigma), compute per-sample radii r_i
get_radii <- function(X, mu, Sigma) {
  df <- length(mu); n <- ncol(X)
  Xm <- X - matrix(mu, nrow = df, ncol = n)
  L  <- t(chol(Sigma))                      # lower Cholesky
  Z  <- forwardsolve(L, Xm, upper.tri = FALSE)
  sqrt(colSums(Z^2))
}