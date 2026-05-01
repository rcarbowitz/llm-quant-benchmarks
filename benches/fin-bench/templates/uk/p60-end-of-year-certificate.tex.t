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
\fancyhead[L]{P60 End of Year Certificate}
\fancyhead[R]{Tax Year <<tax_year>>}
\fancyfoot[C]{\thepage}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.5em}

\begin{document}

\begin{center}
{\Large\bfseries P60 End of Year Certificate}\\[0.2em]
{\large Tax Year ending 5 April <<tax_year_end>>}
\end{center}

\vspace{0.5em}\hrule\vspace{1em}

\begin{tabular}{@{}lp{8cm}@{}}
\toprule
Employee Name & <<employee_name>> \\
National Insurance Number & <<ni_number>> \\
Tax Code & <<tax_code>> \\
Works/Payroll Number & <<payroll_number>> \\
\midrule
Employer Name & <<employer_name>> \\
Employer PAYE Reference & <<paye_reference>> \\
\bottomrule
\end{tabular}

\section*{Pay and Income Tax Details}
\renewcommand{\arraystretch}{1.2}
\begin{tabular}{@{}lr@{}}
\toprule
\textbf{Item} & \textbf{Amount (GBP)} \\
\midrule
<<previous_employment_block>>
Pay -- This Employment & <<pay_this_display>> \\
Total Pay for Year & <<total_pay_display>> \\
Tax Deducted -- This Employment & <<tax_this_display>> \\
Total Tax for Year & <<total_tax_display>> \\
\bottomrule
\end{tabular}

\section*{National Insurance Contributions}
\begin{tabular}{@{}lr@{}}
\toprule
\textbf{Item} & \textbf{Amount (GBP)} \\
\midrule
Earnings at LEL & <<ni_lel_display>> \\
Earnings above LEL up to PT & <<ni_pt_display>> \\
Earnings above PT up to UEL & <<ni_uel_display>> \\
Employee NI Contributions & <<ni_employee_display>> \\
\bottomrule
\end{tabular}

\section*{Statutory Payments and Deductions}
\begin{tabular}{@{}lr@{}}
\toprule
\textbf{Item} & \textbf{Amount (GBP)} \\
\midrule
Statutory Maternity Pay & <<smp_display>> \\
Statutory Paternity Pay & <<spp_display>> \\
Student Loan Deductions & <<student_loan_display>> \\
\bottomrule
\end{tabular}

\section*{Notes}
<<notes>>

\vspace{1em}
\small\textit{Please keep this certificate. You may need it to claim back any tax you have overpaid, or to renew tax credits.}

\end{document}
