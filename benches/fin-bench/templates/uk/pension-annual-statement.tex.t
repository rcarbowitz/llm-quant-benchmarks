\documentclass[11pt,a4paper]{article}
\usepackage[a4paper,margin=2cm]{geometry}
\usepackage{array}
\usepackage{booktabs}
\usepackage{titlesec}
\usepackage{fancyhdr}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{textcomp}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{<<provider_name>>}
\fancyhead[R]{Pension Annual Statement}
\fancyfoot[C]{\thepage}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.5em}

\begin{document}

\begin{center}
{\Large\bfseries Workplace Pension Annual Statement}\\[0.2em]
{\large Plan Year <<plan_year>>}
\end{center}

\vspace{0.5em}\hrule\vspace{1em}

\textbf{Member:} <<member_name>> \\
\textbf{National Insurance Number:} <<ni_number>> \\
\textbf{Statement Date:} <<statement_date>>

\section*{Scheme Details}
\begin{tabular}{@{}lp{8cm}@{}}
\toprule
Scheme Name & <<scheme_name>> \\
Provider & <<provider_name>> \\
Member Reference & <<member_ref>> \\
Statement Period & <<statement_period>> \\
Selected Retirement Age & <<retirement_age>> \\
\bottomrule
\end{tabular}

\section*{Contributions This Year}
\renewcommand{\arraystretch}{1.2}
\begin{tabular}{@{}lr@{}}
\toprule
\textbf{Source} & \textbf{Amount (GBP)} \\
\midrule
Employee Contributions & <<employee_contrib_display>> \\
Employer Contributions & <<employer_contrib_display>> \\
<<extra_contrib_row>>
\midrule
\textbf{Total Contributions} & \textbf{<<total_contrib_display>>} \\
\bottomrule
\end{tabular}

\section*{Pot Activity}
\begin{tabular}{@{}lr@{}}
\toprule
\textbf{Item} & \textbf{Amount (GBP)} \\
\midrule
Opening Pot Value & <<opening_pot_display>> \\
Total Contributions & <<total_contrib_display>> \\
Investment Growth & <<growth_display>> \\
Charges & <<charges_display>> \\
\midrule
\textbf{Closing Pot Value} & \textbf{<<closing_pot_display>>} \\
\bottomrule
\end{tabular}

\section*{Projection at Retirement}
Estimated pot value at age <<retirement_age>>: \textbf{<<projected_pot_display>>}

\section*{Notes}
<<notes>>

\vspace{1em}
\small\textit{Annual allowance for pension contributions is generally \textsterling60,000 across all schemes. Tax relief applies subject to HMRC rules.}

\end{document}
