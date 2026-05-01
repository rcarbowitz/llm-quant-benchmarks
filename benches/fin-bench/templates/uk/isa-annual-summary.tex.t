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
\fancyhead[L]{HM Revenue \& Customs}
\fancyhead[R]{ISA Annual Statement}
\fancyfoot[C]{\thepage}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.5em}

\begin{document}

\begin{center}
{\Large\bfseries Individual Savings Account (ISA)}\\[0.2em]
{\large Annual Statement for Tax Year <<tax_year>>}
\end{center}

\vspace{0.5em}\hrule\vspace{1em}

\textbf{Account Holder:} <<account_holder_name>> \\
\textbf{National Insurance Number:} <<ni_number>> \\
\textbf{Statement Date:} <<statement_date>>

\section*{Account Details}
\begin{tabular}{@{}lp{8cm}@{}}
\toprule
ISA Type & <<isa_type>> \\
Provider & <<provider_name>> \\
Account Number & <<account_number>> \\
Tax Year Period & <<tax_year_period>> \\
\bottomrule
\end{tabular}

\section*{Summary of Activity}
\renewcommand{\arraystretch}{1.2}
\begin{tabular}{@{}lr@{}}
\toprule
\textbf{Item} & \textbf{Amount (GBP)} \\
\midrule
Opening Balance & <<opening_balance_display>> \\
Total Subscriptions This Year & <<contributions_display>> \\
Interest / Investment Growth & <<growth_display>> \\
Withdrawals & <<withdrawals_display>> \\
\midrule
\textbf{Closing Balance} & \textbf{<<closing_balance_display>>} \\
\bottomrule
\end{tabular}

\section*{Notes}
<<notes>>

\vspace{1em}
\small\textit{The annual ISA subscription limit for tax year <<tax_year>> is \textsterling20,000 across all ISA types held by an individual.}

\end{document}
