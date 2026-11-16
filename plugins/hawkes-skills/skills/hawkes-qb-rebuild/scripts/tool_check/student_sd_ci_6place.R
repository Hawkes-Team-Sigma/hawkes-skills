# DBS bond-fund style: sd interval, endpoints 4 dp, book route = variance endpoints to 6 places then square root
a <- commandArgs(TRUE); n <- as.numeric(a[1]); s <- as.numeric(a[2]); cl <- as.numeric(a[3]); dp <- if (length(a) > 3) as.numeric(a[4]) else 4
df <- n - 1; al <- 1 - cl
f <- function(x) formatC(x, format = "f", digits = dp)
tech <- sqrt(df * s^2 / qchisq(c(1 - al / 2, al / 2), df))
xr <- round(qchisq(1 - al / 2, df), 3); xl <- round(qchisq(al / 2, df), 3)
v <- round(df * s^2 / c(xr, xl), 6)
cat("tech", f(tech), " table", f(sqrt(v)), if (any(f(tech) != f(sqrt(v)))) " DIFFER" else "", "\n")
cat("no-sqrt", f(round(df * s^2 / c(xr, xl), 6)), "\n")
