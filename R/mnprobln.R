# mnprobln.R
# Log-density of MVN for columns of x (df x nsamps), with mean mu, cov Sigma.
# Returns a length-nsamps vector of log pdf values.

mnprobln <- function(x, mu, Sigma) {
  mu <- as.numeric(mu)
  df <- length(mu)

  # Coerce x -> df x nsamps (cols = samples), accepting a vector or a t()'d matrix
  if (is.null(dim(x))) {
    X <- matrix(as.numeric(x), nrow = df, ncol = 1)
  } else if (nrow(x) == df) {
    X <- x
  } else if (ncol(x) == df) {
    X <- t(x)
  } else {
    stop("mnprobln: 'x' must have length df or one dimension equal to df.")
  }

  nsamps <- ncol(X)

  # Center columns by mu
  Xc <- X - matrix(mu, nrow = df, ncol = nsamps)

  # Cholesky: Sigma = L %*% t(L) with L lower-triangular
  # (R's chol returns upper-tri; take transpose)
  L <- t(chol(Sigma))

  # Solve L %*% Z = Xc  (forward substitution), then r^2 = colSums(Z^2)
  Z  <- forwardsolve(L, Xc, upper.tri = FALSE, transpose = FALSE)
  r2 <- colSums(Z^2)

  # Constant term: (df/2) log(2π) + 0.5 log|Sigma|, and 0.5*log|Sigma| = sum(log(diag(L)))
  const <- (df / 2) * log(2 * pi) + sum(log(diag(L)))

  # y_j = -0.5 * r_j^2 - const
  as.numeric(-0.5 * r2 - const)
}
