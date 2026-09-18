#!/usr/bin/env Rscript

args <- commandArgs(trailingOnly = TRUE)

usage <- function(status = 0) {
  cat(
    "Usage:\n",
    "  Rscript render_sciname_phylogeny.R --tree input.treefile --out output_stem [options]\n\n",
    "Options:\n",
    "  --tree PATH                    Input Newick or IQ-TREE .treefile\n",
    "  --out PATH                     Output stem or path; extension is replaced by --formats [required]\n",
    "  --formats LIST                 Comma-separated output formats [pdf,svg]\n",
    "  --outgroup LABEL               Optional exact tip label for ape::root()\n",
    "  --align TRUE|FALSE             Align tip labels with guide lines [FALSE]\n",
    "  --reverse TRUE|FALSE           Reverse x axis for right-side panels [FALSE]\n",
    "  --last-taxon-rank VALUE        last_taxon_rank for style_tree_label() [genus]\n",
    "  --sh-cutoff NUMBER             SH-aLRT threshold [80]\n",
    "  --boot-cutoff NUMBER           UFBoot threshold [95]\n",
    "  --single-value ufboot|sh_alrt  Meaning of one-value support labels [ufboot]\n",
    "  --missing-mark TEXT            Mark for failed support components [-]\n",
    "  --drop-accession-version TRUE|FALSE  Remove terminal accession version suffix [TRUE]\n",
    "  --font FAMILY                  Text family [Arial]\n",
    "  --label-size NUMBER            Tip label size [3.2]\n",
    "  --node-size NUMBER             Node label size [2.6]\n",
    "  --offset NUMBER                Tip label offset [0]\n",
    "  --left-expand NUMBER           Left display expansion [auto on label side]\n",
    "  --right-expand NUMBER          Right display expansion [auto on label side]\n",
    "  --treescale TRUE|FALSE         Add geom_treescale() below the tree [TRUE]\n",
    "  --treescale-width NUMBER|auto  Scale bar width; auto uses rounded tree span / 10 [auto]\n",
    "  --treescale-x NUMBER|auto      Scale bar x position [auto]\n",
    "  --treescale-y NUMBER           Scale bar y position [-0.5]\n",
    "  --treescale-line-size NUMBER   Scale bar line size [0.5]\n",
    "  --treescale-font-size NUMBER   Scale bar font size [3.0]\n",
    "  --treescale-offset NUMBER      Vertical offset from bar to width label [0.35]\n",
    "  --width NUMBER                 Output width in inches [8]\n",
    "  --height NUMBER                Output height in inches [6]\n",
    "  --dpi NUMBER                   Raster DPI [300]\n",
    "  --label-preview PATH           CSV of raw and styled tips [output_stem.labels.csv]\n",
    "  --help                         Show this help\n",
    sep = ""
  )
  quit(status = status)
}

parse_args <- function(x) {
  opts <- list()
  i <- 1
  while (i <= length(x)) {
    key <- x[[i]]
    if (key %in% c("-h", "--help")) {
      usage(0)
    }
    if (!startsWith(key, "--")) {
      stop("Unexpected argument: ", key, call. = FALSE)
    }
    name <- sub("^--", "", key)
    if (i == length(x) || startsWith(x[[i + 1]], "--")) {
      opts[[name]] <- TRUE
      i <- i + 1
    } else {
      opts[[name]] <- x[[i + 1]]
      i <- i + 2
    }
  }
  opts
}

get_opt <- function(opts, name, default = NULL) {
  value <- opts[[name]]
  if (is.null(value)) default else value
}

as_flag <- function(x, name) {
  if (is.logical(x)) {
    return(x)
  }
  value <- tolower(as.character(x))
  if (value %in% c("true", "t", "1", "yes", "y")) {
    return(TRUE)
  }
  if (value %in% c("false", "f", "0", "no", "n")) {
    return(FALSE)
  }
  stop("Option --", name, " must be TRUE or FALSE.", call. = FALSE)
}

as_number <- function(x, name) {
  value <- suppressWarnings(as.numeric(x))
  if (length(value) != 1 || is.na(value)) {
    stop("Option --", name, " must be numeric.", call. = FALSE)
  }
  value
}

as_positive_number <- function(x, name) {
  value <- as_number(x, name)
  if (!is.finite(value) || value <= 0) {
    stop("Option --", name, " must be a positive finite number.", call. = FALSE)
  }
  value
}

as_number_or_auto <- function(x, name) {
  if (is.null(x)) {
    return(NULL)
  }
  value <- tolower(as.character(x))
  if (value %in% c("auto", "default", "null", "none")) {
    return(NULL)
  }
  as_number(x, name)
}

as_formats <- function(x, name) {
  allowed <- c(
    "png",
    "pdf",
    "svg",
    "eps",
    "ps",
    "tex",
    "jpeg",
    "jpg",
    "tiff",
    "bmp"
  )
  parts <- unlist(strsplit(tolower(as.character(x)), "[,[:space:]]+"))
  parts <- sub("^\\.", "", parts[nzchar(parts)])
  if (!length(parts)) {
    stop("Option --", name, " must contain at least one format.", call. = FALSE)
  }
  invalid <- setdiff(parts, allowed)
  if (length(invalid)) {
    stop(
      "Option --",
      name,
      " contains unsupported format(s): ",
      paste(invalid, collapse = ", "),
      call. = FALSE
    )
  }
  unique(parts)
}

require_package <- function(pkg) {
  if (!requireNamespace(pkg, quietly = TRUE)) {
    stop("Required R package is not installed: ", pkg, call. = FALSE)
  }
}

tree_horizontal_span <- function(phy) {
  depths <- NULL
  if (
    !is.null(phy$edge.length) &&
      length(phy$edge.length) == nrow(phy$edge) &&
      all(is.finite(phy$edge.length))
  ) {
    depths <- ape::node.depth.edgelength(phy)
  }
  if (is.null(depths) || any(!is.finite(depths))) {
    depths <- ape::node.depth(phy, method = 2)
  }
  finite_depths <- depths[is.finite(depths)]
  if (!length(finite_depths)) {
    return(1)
  }
  span <- diff(range(finite_depths))
  if (!is.finite(span) || span <= 0) 1 else span
}

rounded_treescale_width <- function(span) {
  target <- span / 10
  if (!is.finite(target) || target <= 0) {
    return(1)
  }
  signif(target, digits = 1)
}

# Measure in physical units; branch-length coordinates remain unchanged.
text_width_mm <- function(labels, size, family) {
  plain <- gsub("[*]", "", labels)
  points <- size * 72.27 / 25.4
  normal <- systemfonts::string_width(plain, family = family, size = points)
  italic <- systemfonts::string_width(
    plain,
    family = family,
    size = points,
    italic = TRUE
  )
  pmax(normal, italic) * 25.4 / 72 * 1.03 + 1
}

place_supports <- function(
  data,
  tip_widths,
  x_limits,
  panel_width,
  panel_height,
  size,
  tip_size,
  family,
  tip_positions
) {
  x_per_mm <- diff(x_limits) / panel_width
  y_per_mm <- (sum(data$isTip) + 2.5) / panel_height
  parents <- data[match(data$parent, data$node), ]
  edge <- data$node != data$parent
  # Horizontal and vertical branch rectangles, inflated by a small clearance.
  clearance_x <- 0.4 * x_per_mm
  clearance_y <- 0.4 * y_per_mm
  boxes <- rbind(
    data.frame(
      left = pmin(data$x, parents$x)[edge] - clearance_x,
      right = pmax(data$x, parents$x)[edge] + clearance_x,
      bottom = data$y[edge] - clearance_y,
      top = data$y[edge] + clearance_y
    ),
    data.frame(
      left = parents$x[edge] - clearance_x,
      right = parents$x[edge] + clearance_x,
      bottom = pmin(data$y, parents$y)[edge] - clearance_y,
      top = pmax(data$y, parents$y)[edge] + clearance_y
    )
  )
  tips <- data[data$isTip, ]
  boxes <- rbind(
    boxes,
    data.frame(
      left = tip_positions,
      right = tip_positions + tip_widths * x_per_mm,
      bottom = tips$y - tip_size * y_per_mm / 2,
      top = tips$y + tip_size * y_per_mm / 2
    )
  )
  nodes <- data[!data$isTip & !is.na(data$label) & nzchar(data$label), ]
  nodes <- nodes[order(nodes$y), ]
  nodes$anchor_x <- nodes$x
  nodes$anchor_y <- nodes$y
  widths <- text_width_mm(nodes$label, size, family) * x_per_mm
  nodes$leader_x <- nodes$x
  half_height <- (size + 0.6) * y_per_mm / 2
  for (i in seq_len(nrow(nodes))) {
    # Search nearest free rectangle deterministically; leaders retain node identity.
    candidates <- expand.grid(
      dx = seq(0, diff(x_limits) * 0.8, length.out = 100),
      dy = c(0.35, -0.35, 0.65, -0.65, 1, -1, 1.5, -1.5)
    )
    candidates$cx <- nodes$anchor_x[i] -
      widths[i] / 2 -
      clearance_x -
      candidates$dx
    candidates$cy <- nodes$anchor_y[i] + candidates$dy
    cost <- (candidates$dx / x_per_mm)^2 +
      (candidates$dy / y_per_mm)^2
    found <- FALSE
    for (j in order(cost)) {
      cx <- candidates$cx[j]
      cy <- candidates$cy[j]
      box <- c(
        cx - widths[i] / 2,
        cx + widths[i] / 2,
        cy - half_height,
        cy + half_height
      )
      if (
        box[1] < x_limits[1] ||
          box[2] > x_limits[2] ||
          box[3] < 0.6 ||
          box[4] > sum(data$isTip) + 0.8
      ) {
        next
      }
      overlap <- box[1] < boxes$right &
        box[2] > boxes$left &
        box[3] < boxes$top &
        box[4] > boxes$bottom
      if (any(overlap)) {
        next
      }
      if (i > 1) {
        # Avoid crossed node leaders without imposing an artificial node order.
        cross <- function(a, b, c) {
          (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1])
        }
        a <- c(nodes$anchor_x[i], nodes$anchor_y[i])
        b <- c(box[2], cy)
        crosses <- vapply(
          seq_len(i - 1),
          function(k) {
            c <- c(nodes$anchor_x[k], nodes$anchor_y[k])
            d <- c(nodes$leader_x[k], nodes$y[k])
            cross(a, b, c) * cross(a, b, d) < 0 &&
              cross(c, d, a) * cross(c, d, b) < 0
          },
          logical(1)
        )
        if (any(crosses)) next
      }
      nodes$x[i] <- cx
      nodes$leader_x[i] <- box[2]
      nodes$y[i] <- cy
      boxes <- rbind(
        boxes,
        data.frame(left = box[1], right = box[2], bottom = box[3], top = box[4])
      )
      found <- TRUE
      break
    }
    if (!found) {
      stop(
        "No collision-free support position for node ",
        nodes$node[i],
        "; increase --width or --height.",
        call. = FALSE
      )
    }
  }
  nodes
}

output_paths <- function(out_path, formats) {
  out_stem <- output_stem(out_path)
  stats::setNames(paste0(out_stem, ".", formats), formats)
}

output_stem <- function(out_path) {
  out_ext <- tolower(tools::file_ext(out_path))
  out_stem <- out_path
  if (nzchar(out_ext)) {
    out_stem <- sub(
      paste0("\\.", out_ext, "$"),
      "",
      out_path,
      ignore.case = TRUE
    )
  }
  out_stem
}

save_device_for_ext <- function(ext) {
  switch(
    ext,
    pdf = grDevices::cairo_pdf,
    svg = svglite::svglite,
    png = grDevices::png,
    jpeg = grDevices::jpeg,
    jpg = grDevices::jpeg,
    tiff = grDevices::tiff,
    bmp = grDevices::bmp,
    eps = grDevices::cairo_ps,
    ps = grDevices::cairo_ps,
    tex = grDevices::pictex,
    stop("No explicit graphics device is configured for: ", ext, call. = FALSE)
  )
}

project_figure_helper <- function() {
  candidate <- file.path(getwd(), "scripts", "figure-output.R")
  if (!file.exists(candidate)) {
    return(NULL)
  }
  normalizePath(candidate, mustWork = TRUE)
}

load_project_save_function <- function(path) {
  helper_env <- new.env(parent = globalenv())
  sys.source(path, envir = helper_env)
  save_function <- helper_env$save_paper_figure
  if (!is.function(save_function)) {
    stop(
      "Project figure helper must define save_paper_figure(): ",
      path,
      call. = FALSE
    )
  }
  save_function
}

save_plot_outputs <- function(plot, out_path, formats, width, height, dpi) {
  paths <- output_paths(out_path, formats)
  out_stem <- output_stem(out_path)
  helper_path <- project_figure_helper()
  remaining_formats <- formats
  backend <- "explicit-device-fallback"

  if (!is.null(helper_path) && all(c("pdf", "svg") %in% formats)) {
    save_paper_figure <- load_project_save_function(helper_path)
    save_paper_figure(
      plot = plot,
      stem = out_stem,
      width_mm = width * 25.4,
      height_mm = height * 25.4
    )
    remaining_formats <- setdiff(formats, c("pdf", "svg"))
    backend <- "project-helper"
  }

  for (format in remaining_formats) {
    path <- paths[[format]]
    out_dir <- dirname(path)
    if (!dir.exists(out_dir)) {
      dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)
    }

    ggplot2::ggsave(
      filename = path,
      plot = plot,
      width = width,
      height = height,
      units = "in",
      dpi = dpi,
      limitsize = FALSE,
      device = save_device_for_ext(format),
      bg = "white"
    )
  }

  list(paths = paths, backend = backend, helper = helper_path)
}

if (!length(args)) {
  usage(1)
}

opts <- parse_args(args)

tree_path <- get_opt(opts, "tree")
out_path <- get_opt(opts, "out")
if (is.null(tree_path) || is.null(out_path)) {
  usage(1)
}
if (!file.exists(tree_path)) {
  stop("Tree file does not exist: ", tree_path, call. = FALSE)
}
formats <- as_formats(get_opt(opts, "formats", "pdf,svg"), "formats")

if ("svg" %in% formats) {
  require_package("svglite")
}

for (pkg in c(
  "ape",
  "ggplot2",
  "ggtree",
  "marquee",
  "ggbipartite",
  "stringr",
  "systemfonts"
)) {
  require_package(pkg)
}

align <- as_flag(get_opt(opts, "align", "FALSE"), "align")
reverse_axis <- as_flag(get_opt(opts, "reverse", "FALSE"), "reverse")
drop_accession_version <- as_flag(
  get_opt(opts, "drop-accession-version", "TRUE"),
  "drop-accession-version"
)

last_taxon_rank <- get_opt(opts, "last-taxon-rank", "genus")
if (identical(last_taxon_rank, "") || tolower(last_taxon_rank) == "none") {
  last_taxon_rank <- NA_character_
}

sh_cutoff <- as_number(get_opt(opts, "sh-cutoff", "80"), "sh-cutoff")
boot_cutoff <- as_number(get_opt(opts, "boot-cutoff", "95"), "boot-cutoff")
single_value <- get_opt(opts, "single-value", "ufboot")
if (!single_value %in% c("ufboot", "sh_alrt")) {
  stop("--single-value must be 'ufboot' or 'sh_alrt'.", call. = FALSE)
}

missing_mark <- get_opt(opts, "missing-mark", "-")
font <- get_opt(opts, "font", "Arial")
label_size <- as_positive_number(
  get_opt(opts, "label-size", "3.2"),
  "label-size"
)
node_size <- as_positive_number(get_opt(opts, "node-size", "2.6"), "node-size")
offset <- as_number(get_opt(opts, "offset", "0"), "offset")
width <- as_positive_number(get_opt(opts, "width", "8"), "width")
height <- as_positive_number(get_opt(opts, "height", "6"), "height")
dpi <- as_positive_number(get_opt(opts, "dpi", "300"), "dpi")

left_default <- if (reverse_axis) "0.30" else "0.15"
right_default <- if (reverse_axis) "0.15" else "0.30"
left_expand <- as_number(
  get_opt(opts, "left-expand", left_default),
  "left-expand"
)
right_expand <- as_number(
  get_opt(opts, "right-expand", right_default),
  "right-expand"
)
treescale <- as_flag(get_opt(opts, "treescale", "TRUE"), "treescale")
treescale_width_user <- as_number_or_auto(
  get_opt(opts, "treescale-width", "auto"),
  "treescale-width"
)
treescale_x <- as_number_or_auto(
  get_opt(opts, "treescale-x", "auto"),
  "treescale-x"
)
treescale_y <- as_number(get_opt(opts, "treescale-y", "-0.5"), "treescale-y")
treescale_line_size <- as_number(
  get_opt(opts, "treescale-line-size", "0.5"),
  "treescale-line-size"
)
treescale_font_size <- as_number(
  get_opt(opts, "treescale-font-size", "3.0"),
  "treescale-font-size"
)
treescale_offset <- as_number(
  get_opt(opts, "treescale-offset", "0.35"),
  "treescale-offset"
)

tree <- ape::read.tree(tree_path)
if (is.null(tree) || !inherits(tree, "phylo")) {
  stop("Input could not be read as an ape::phylo tree.", call. = FALSE)
}

outgroup <- get_opt(opts, "outgroup")
if (!is.null(outgroup)) {
  if (!outgroup %in% tree$tip.label) {
    stop(
      "--outgroup must exactly match one of the tree tip labels. Missing: ",
      outgroup,
      call. = FALSE
    )
  }
  tree <- ape::root(tree, outgroup = outgroup, resolve.root = TRUE)
}

tree_span <- tree_horizontal_span(tree)
treescale_width <- treescale_width_user
if (is.null(treescale_width)) {
  treescale_width <- rounded_treescale_width(tree_span)
}

tree_pretty <- tree
raw_tip_labels <- tree$tip.label
styled_tip_labels <- raw_tip_labels |>
  stringr::str_replace_all(
    stringr::regex("_+ORM_+", ignore_case = TRUE),
    "_(ORM)_"
  )

if (drop_accession_version) {
  styled_tip_labels <- stringr::str_remove(styled_tip_labels, "\\.\\d+$")
}

mixed_label <- grepl("mycobiont", styled_tip_labels, ignore.case = TRUE)
styled_tip_labels[!mixed_label] <- ggbipartite::style_sciname(
  styled_tip_labels[!mixed_label]
)
styled_tip_labels[mixed_label] <- ggbipartite::style_tree_label(
  styled_tip_labels[mixed_label],
  last_taxon_rank = last_taxon_rank
)
tree_pretty$tip.label <- styled_tip_labels

if (is.null(tree$node.label)) {
  tree_pretty$node.label <- rep("", tree$Nnode)
} else {
  tree_pretty$node.label <- ggbipartite::format_node_support(
    x = tree$node.label,
    sh_alrt_cutoff = sh_cutoff,
    boot_cutoff = boot_cutoff,
    missing_mark = missing_mark,
    single_value = single_value
  )
  tree_pretty$node.label[is.na(tree_pretty$node.label)] <- ""
}

label_preview <- data.frame(
  raw_label = raw_tip_labels,
  styled_label = styled_tip_labels,
  stringsAsFactors = FALSE
)

preview_path <- get_opt(
  opts,
  "label-preview",
  paste0(output_stem(out_path), ".labels.csv")
)
if (!is.null(preview_path)) {
  dir.create(dirname(preview_path), recursive = TRUE, showWarnings = FALSE)
  utils::write.csv(label_preview, preview_path, row.names = FALSE)
}

tip_hjust <- if (reverse_axis) 1 else 0

p <- ggtree::ggtree(tree_pretty)
panel_width <- width * 25.4 - 4
panel_height <- height * 25.4 - 4
tip_data <- p$data[p$data$isTip, ]
tip_widths <- text_width_mm(tip_data$label, label_size, font)
if (any(tip_widths >= panel_width * 0.9)) {
  stop(
    "Tip labels exceed the available figure width; increase --width.",
    call. = FALSE
  )
}
root_expand <- if (reverse_axis) right_expand else left_expand
tip_expand <- if (reverse_axis) left_expand else right_expand
x_min <- min(p$data$x) - tree_span * root_expand
tip_x <- if (align) rep(max(tip_data$x), nrow(tip_data)) else tip_data$x
fraction <- tip_widths / panel_width
required_max <- max((tip_x + abs(offset) - fraction * x_min) / (1 - fraction))
tip_option <- if (reverse_axis) "left-expand" else "right-expand"
x_max <- if (is.null(opts[[tip_option]])) {
  max(max(p$data$x), required_max)
} else {
  max(p$data$x) + tree_span * tip_expand
}
if (x_max + 1e-10 < required_max) {
  stop(
    "Explicit label-side expansion is too small; increase it or omit it for auto fit.",
    call. = FALSE
  )
}
limits <- c(x_min, x_max)
support_data <- place_supports(
  p$data,
  tip_widths,
  limits,
  panel_width,
  panel_height,
  node_size,
  label_size,
  font,
  tip_x + abs(offset)
)
dir.create(
  dirname(output_stem(out_path)),
  recursive = TRUE,
  showWarnings = FALSE
)
utils::write.csv(
  support_data[, c(
    "node",
    "label",
    "anchor_x",
    "anchor_y",
    "x",
    "y",
    "leader_x"
  )],
  paste0(output_stem(out_path), ".supports.csv"),
  row.names = FALSE
)
p <- p +
  ggbipartite::geom_tipmarquee(
    align = align,
    hjust = tip_hjust,
    linetype = "dotted",
    linesize = 0.35,
    size = label_size,
    family = font,
    offset = offset
  ) +
  ggplot2::geom_segment(
    data = support_data,
    mapping = ggplot2::aes(
      x = anchor_x,
      y = anchor_y,
      xend = leader_x,
      yend = y
    ),
    inherit.aes = FALSE,
    colour = "grey60",
    linewidth = 0.15
  ) +
  ggplot2::geom_text(
    data = support_data,
    mapping = ggplot2::aes(x = x, y = y, label = label),
    inherit.aes = FALSE,
    hjust = 0.5,
    vjust = 0.5,
    size = node_size,
    family = font
  ) +
  ggplot2::coord_cartesian(
    clip = "off",
    ylim = c(-1.5, length(tree$tip.label) + 1)
  ) +
  ggplot2::theme(plot.margin = ggplot2::margin(2, 2, 2, 2, unit = "mm")) +
  ggplot2::scale_y_continuous(expand = ggplot2::expansion(mult = 0))

if (treescale) {
  p <- p +
    ggtree::geom_treescale(
      x = treescale_x,
      y = treescale_y,
      width = treescale_width,
      offset = treescale_offset,
      linesize = treescale_line_size,
      fontsize = treescale_font_size,
      family = font
    )
}

scale_expand <- ggplot2::expansion(mult = 0)
if (reverse_axis) {
  p <- p + ggplot2::scale_x_reverse(limits = rev(limits), expand = scale_expand)
} else {
  p <- p + ggplot2::scale_x_continuous(limits = limits, expand = scale_expand)
}

save_result <- save_plot_outputs(p, out_path, formats, width, height, dpi)
for (path in save_result$paths) {
  message("Wrote: ", normalizePath(path, mustWork = FALSE))
}
message("Save backend: ", save_result$backend)
if (!is.null(save_result$helper)) {
  message("Project figure helper: ", save_result$helper)
}
if (treescale) {
  message(
    "Scale bar width: ",
    format(treescale_width, scientific = FALSE, trim = TRUE),
    " (tree horizontal span: ",
    format(tree_span, scientific = FALSE, trim = TRUE),
    ")"
  )
}
if (!is.null(preview_path)) {
  message(
    "Wrote label preview: ",
    normalizePath(preview_path, mustWork = FALSE)
  )
}
