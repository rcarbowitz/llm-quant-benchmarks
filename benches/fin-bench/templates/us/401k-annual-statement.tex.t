\documentclass[11pt,letterpaper]{article}
\usepackage[letterpaper,margin=1in]{geometry}
\usepackage{array}
\usepackage{booktabs}
\usepackage{fancyhdr}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{<<provider_name>>}
\fancyhead[R]{401(k) Annual Statement}
\fancyfoot[C]{\thepage}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.5em}

\begin{document}

\begin{center}
{\Large\bfseries 401(k) Retirement Plan}\\[0.2em]
{\large Annual Participant Statement -- Plan Year <<plan_year>>}
\end{center}

\vspace{0.5em}\hrule\vspace{1em}

\textbf{Participant:} <<participant_name>> \\
\textbf{Social Security Number:} <<ssn_display>> \\
\textbf{Date of Birth:} <<date_of_birth>> \\
\textbf{Statement Period:} <<statement_period>>

\section*{Plan Information}
\begin{tabular}{@{}lp{8cm}@{}}
\toprule
Plan Sponsor / Employer & <<employer_name>> \\
Plan ID & <<plan_id>> \\
Vesting Status & <<vesting_pct>>\% \\
\bottomrule
\end{tabular}

\section*{Account Activity}
\renewcommand{\arraystretch}{1.2}
\begin{tabular}{@{}lr@{}}
\toprule
\textbf{Activity} & \textbf{Amount (USD)} \\
\midrule
Beginning Balance & <<beginning_balance_display>> \\
Employee Pre-Tax Contributions & <<employee_contributions_display>> \\
Employer Match & <<employer_match_display>> \\
Investment Earnings (Loss) & <<investment_earnings_display>> \\
Distributions / Withdrawals & <<distributions_display>> \\
Loans Outstanding & <<loans_display>> \\
\midrule
\textbf{Ending Balance} & \textbf{<<ending_balance_display>>} \\
\bottomrule
\end{tabular}

\section*{Notes}
<<notes>>

\vspace{1em}
\small\textit{The IRS elective deferral limit for plan year <<plan_year>> is \$<<deferral_limit>>. Participants age 50 or older may make additional catch-up contributions of up to \$<<catchup_limit>>.}

\end{document}
