# Student's work for a chi-square interval, from the page only.
# Rscript ci.R sd|var n value c dp [given=s|s2]
a <- commandArgs(TRUE)
kind <- a[1]; n <- as.numeric(a[2]); val <- as.numeric(a[3]); cl <- as.numeric(a[4]); dp <- as.numeric(a[5])
given <- if (length(a) >= 6) a[6] else if (kind == "sd") "s" else "s2"
s2 <- if (given == "s") val^2 else val
df <- n - 1; al <- 1 - cl
tech <- (n - 1) * s2 / qchisq(c(1 - al / 2, al / 2), df)
rows <- c(1:30, seq(40, 100, 10))
tabval <- function(p, d) {               # the book's table: 3 decimals, closest printed row, mean when halfway
  if (d %in% rows) return(round(qchisq(p, d), 3))
  lo <- max(rows[rows < d]); hi <- min(rows[rows > d])
  if (d - lo == hi - d) return((round(qchisq(p, lo), 3) + round(qchisq(p, hi), 3)) / 2)
  r <- if (d - lo < hi - d) lo else hi
  round(qchisq(p, r), 3)
}
xr <- tabval(1 - al / 2, df); xl <- tabval(al / 2, df)
tab <- (n - 1) * round(s2, 6) / c(xr, xl)
if (kind == "sd") { tech <- sqrt(tech); tab <- sqrt(tab) }
f <- function(x) formatC(x, format = "f", digits = dp)
cat("tech  ", f(tech), "\n")
cat("table ", f(tab), "  (table values", xr, xl, ")\n")
sw <- if (kind == "sd") (n - 1) * s2 / c(xr, xl) else sqrt((n - 1) * s2 / c(xr, xl))
cat("other-param (mistake) ", f(sw), "\n")
cat("endpoints switched ", f(rev(tech)), "\n")
