\documentclass[10pt,letterpaper]{article}
\usepackage[letterpaper,margin=1.5cm]{geometry}
\usepackage{array}
\usepackage{booktabs}
\usepackage{titlesec}
\usepackage{fancyhdr}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{textcomp}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{Form 1099-R}
\fancyhead[R]{Tax Year <<tax_year>>}
\fancyfoot[C]{\thepage}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.4em}

\begin{document}

\begin{center}
{\Large\bfseries Form 1099-R}\\[0.1em]
{\large Distributions From Pensions, Annuities, Retirement or Profit-Sharing Plans, IRAs, etc.}\\[0.1em]
{<<corrected_marker>>}
\end{center}

\vspace{0.4em}\hrule\vspace{0.8em}

\begin{tabular}{@{}p{8cm}p{8cm}@{}}
\toprule
\textbf{PAYER'S Name, Address, ZIP} & \textbf{RECIPIENT'S Name, Address, ZIP} \\
<<payer_name>> & <<recipient_name>> \\
<<payer_address>> & <<recipient_address>> \\
\midrule
\textbf{PAYER'S TIN:} <<payer_tin>> & \textbf{RECIPIENT'S TIN:} <<ssn_display>> \\
\bottomrule
\end{tabular}

\vspace{0.6em}
\textbf{Account Number:} <<account_number>>

\section*{Reportable Amounts}
\renewcommand{\arraystretch}{1.2}
\begin{tabular}{@{}lr@{}}
\toprule
\textbf{Box} & \textbf{Amount (USD)} \\
\midrule
1.\ Gross Distribution & <<gross_distribution_display>> \\
2a.\ Taxable Amount & <<taxable_amount_display>> \\
4.\ Federal Income Tax Withheld & <<federal_withheld_display>> \\
5.\ Employee Contributions / Designated Roth & <<employee_contrib_display>> \\
7.\ Distribution Code(s) & <<distribution_code>> \\
14.\ State Tax Withheld & <<state_withheld_display>> \\
15.\ State / Payer's State No. & <<state_payer>> \\
16.\ State Distribution & <<state_distribution_display>> \\
\bottomrule
\end{tabular}

\section*{Notes}
<<notes>>

\vspace{1em}
\small\textit{Distribution code 7 indicates a normal distribution. Code G indicates a direct rollover. See IRS instructions for 1099-R for full code definitions.}

\end{document}
