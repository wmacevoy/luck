#!/usr/bin/env Rscript



binom_luck <- function(k, n, p0) {
  pk <- dbinom(k, n, p0)
  pi <- dbinom(0:n, n, p0)
  sum(pi * (pi >  pk)) + 0.5 * sum(pi * (pi == pk))
}

binom_z_luck <- function(k, n, p0) {
  mu <- n*p0
  Sigma <- n*p0*(1-p0)
  abs((k - mu) / sqrt(Sigma))-sqrt(n-1/2)
}

set.seed(1)
np      <- 100
p_true <- 0.15
p0     <- 0.20
nt  <- 10

k <- rbinom(nt, size = np, prob = p_true)
z_L <- vapply(k, binom_z_luck, numeric(1), n = np, p0 = p0)
L <- vapply(k, binom_luck, numeric(1), n = np, p0 = p0)
print(data.frame(k = k, luck = L, z_luck = z_L))


set.seed(2)
x <- matrix(rbinom(np * nt, size = 1, prob = p_true), nrow = np, ncol = nt)

# per-patient, per-trial z-luck (df = 1)
z_ip <- abs(x - p0) / sqrt(p0 * (1 - p0)) - sqrt(1/2)

# per-trial z-luck (aggregate np patients, df = np)
z_it <- sqrt(colSums((z_ip + sqrt(1/2))^2)) - sqrt(np - 1/2)
k = colSums(x)
print(data.frame(k = k, z_luck = z_it))

z_all <- sqrt(sum((z_it + sqrt(np - 1/2))^2)) - sqrt(np * nt - 1/2)

cat("per-trial z_luck:\n"); print(z_it)
cat("all-trial z_luck:", z_all, "\n")

