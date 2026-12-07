# zluck.R
# x: df x nsamps (columns = samples)
zluck <- function(x, mu, Sigma) {
  mu <- as.numeric(mu)
  df <- length(mu)

  # Coerce x to df x nsamps
  if (is.null(dim(x))) {
    X <- matrix(as.numeric(x), nrow = df, ncol = 1L)
  } else if (nrow(x) == df) {
    X <- x
  } else if (ncol(x) == df) {
    X <- t(x)
  } else {
    stop("zluck: 'x' must have one dimension equal to df.")
  }
  n <- ncol(X)

  # Center
  Xc <- X - matrix(mu, nrow = df, ncol = n)
  # Cholesky: Sigma = L L^T, with L lower-tri (R's chol is upper; transpose)
  L <- t(chol(Sigma))
  # Solve L Z = Xc
  Z <- forwardsolve(L, Xc, upper.tri = FALSE, transpose = FALSE)
  r <- sqrt(colSums(Z^2))
  zl <- r - sqrt(df - 1/2)
  list(zl = as.numeric(zl), df = df, r = as.numeric(r))
}
