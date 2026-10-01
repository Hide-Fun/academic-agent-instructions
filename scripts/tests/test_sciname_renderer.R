# Integration checks require the same plotting packages as the renderer.
script <- normalizePath(
  ".agents/skills/create-sciname-phylogeny/scripts/render_sciname_phylogeny.R"
)
for (pkg in c(
  "ape",
  "ggtree",
  "ggbipartite",
  "marquee",
  "svglite",
  "systemfonts"
)) {
  stopifnot(requireNamespace(pkg, quietly = TRUE))
}
scratch <- tempfile("sciname-check-")
dir.create(scratch)
input <- file.path(scratch, "fixture.treefile")
writeLines(
  "((Coprinellus_disseminatus_subsp._orientalis_OR436412.1:0.1,mycobiont_of_Cremastra_aphylla__OrM__OTU1:0.1)86.2/99:0.1,(Tulosesus_pseudodisseminatus_MH379149.1:0.2,Ephemerocybe_sassii_MH856817:0.2)100/100:0.1);",
  input
)
original <- readLines(input)
run <- function(stem, extra = character()) {
  system2(
    file.path(R.home("bin"), "Rscript"),
    c(
      shQuote(script),
      "--tree",
      shQuote(input),
      "--out",
      shQuote(file.path(scratch, stem)),
      extra
    ),
    stdout = file.path(scratch, paste0(stem, ".log")),
    stderr = file.path(scratch, paste0(stem, ".err"))
  )
}
stopifnot(run("normal") == 0L, run("reverse", c("--reverse", "TRUE")) == 0L)
for (stem in c("normal", "reverse")) {
  labels <- read.csv(file.path(scratch, paste0(stem, ".labels.csv")))
  expected <- "*Coprinellus* *disseminatus* subsp. *orientalis* OR436412"
  stopifnot(expected %in% labels$styled_label)
  stopifnot(any(grepl("(ORM)", labels$styled_label, fixed = TRUE)))
  stopifnot(any(grepl("__OrM__", labels$raw_label, fixed = TRUE)))
  for (ext in c("pdf", "svg", "supports.csv")) {
    stopifnot(file.info(file.path(scratch, paste0(stem, ".", ext)))$size > 0)
  }
  supports <- read.csv(file.path(scratch, paste0(stem, ".supports.csv")))
  stopifnot(all(c("86.2/99", "100/100") %in% supports$label))
  stopifnot(all(is.finite(supports$x)), all(is.finite(supports$y)))
}
stopifnot(run("too-small", c("--right-expand", "0")) != 0L)
stopifnot(!file.exists(file.path(scratch, "too-small.pdf")))
stopifnot(identical(original, readLines(input)))
cat(
  "sciname renderer integration: normal/reverse, names, ORM, sidecars, small-width refusal passed\n"
)
cat("inspection outputs:", scratch, "\n")
