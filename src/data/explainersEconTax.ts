import type { ToolExplainerEntry } from "./explainersFiscal";

export const econTaxExplainers: Record<string, ToolExplainerEntry> = {
  inflation: {
    eyebrow: "Economic Context · Tool #05",
    title: "How the Consumer Price Index (CPI-U) Measures Purchasing Power",
    lead: "The Bureau of Labor Statistics CPI-U series tracks the average change over time in prices paid by urban consumers—representing roughly 93% of the U.S. population—for a representative market basket of goods and services.",
    sections: [
      {
        heading: "The Adjustment Formula and Purchasing-Power Asymmetry",
        body: "Converting a historical dollar amount into another year's prices multiplies the original amount by (CPI_target / CPI_start). Note that cumulative inflation and purchasing-power loss are not symmetric percentages: if cumulative prices rise 100% (doubling), a dollar loses 50% of its purchasing power—not 100%.",
      },
      {
        heading: "What Weighs Most in the CPI Basket",
        body: "Housing (shelter, led by Owners' Equivalent Rent) accounts for roughly a third of the CPI-U index, followed by food, transportation, medical care, and energy. Because every household's actual spending mix differs—renters vs. fixed-rate mortgage holders, commuters vs. remote workers—your personal inflation rate can diverge noticeably from the headline national average.",
      },
      {
        heading: "CPI-U vs. the Federal Reserve's PCE Index",
        body: "While CPI-U is the legal benchmark for Social Security COLAs and TIPS bonds, the Federal Reserve targets the Personal Consumption Expenditures (PCE) price index. PCE adjusts weights more frequently as consumers substitute away from pricier goods and includes employer-paid healthcare, causing PCE inflation to run slightly lower than CPI-U over long periods.",
      },
    ],
    takeaway: "CPI-U is the standard historical yardstick for converting dollar values across decades since 1913, though individual budgets vary with housing and healthcare exposure.",
    related: [
      { href: "/minimum-wage", label: "Inflation-Adjusted Minimum Wage" },
      { href: "/deficit", label: "Federal Deficit & Surplus History" },
      { href: "/tax-brackets", label: "Federal Income Tax Brackets" },
    ],
  },

  "minimum-wage": {
    eyebrow: "Economic Context · Tool #08",
    title: "Nominal Floors vs. Real Purchasing Power Since 1938",
    lead: "Congress sets the federal minimum wage in nominal dollars under the Fair Labor Standards Act (FLSA) without automatic inflation indexing—meaning its real purchasing power peaks on the day of each statutory hike and erodes steadily until Congress acts again.",
    sections: [
      {
        heading: "Why 1968 Remains the Real Purchasing-Power Peak",
        body: "When the statutory minimum wage rose to $1.60 per hour in February 1968, consumer prices were a fraction of today's level. Adjusted into modern CPI-U dollars, that 1968 floor was worth noticeably more in real purchasing power than the $7.25 federal rate enacted in July 2009—which has now gone through the longest stretch without a federal increase since 1938.",
      },
      {
        heading: "Federal Floor vs. State and Local Minimums",
        body: "Because federal law establishes a national baseline rather than a ceiling, more than half of U.S. states and dozens of cities mandate higher minimum wages—many indexed annually to local CPI. As a result, the effective statutory minimum wage faced by the average U.S. worker sits well above $7.25, though workers in states relying on the federal floor still face the 2009 nominal rate.",
      },
      {
        heading: "Evaluating Wage Changes in Real Terms",
        body: "Comparing statutory wages without a price index exaggerates progress over long spans. Converting every historical hike into constant CPI-U dollars reveals whether a legislative increase raised real buying power or merely restored purchasing power lost to prior inflation.",
      },
    ],
    takeaway: "Without automatic CPI indexing, a fixed nominal minimum wage loses real purchasing power every year consumer prices rise.",
    related: [
      { href: "/inflation", label: "U.S. Inflation Calculator (CPI-U)" },
      { href: "/tax-brackets", label: "Federal Income Tax Brackets" },
      { href: "/payroll-tax", label: "Social Security & FICA Payroll Tax" },
    ],
  },

  "tax-brackets": {
    eyebrow: "Economic Context · Tool #09",
    title: "Marginal Brackets, Effective Rates, and Bracket Creep",
    lead: "The U.S. federal income tax is progressive: higher statutory rates apply only to the slices of taxable income above each threshold, never retroactively to your entire paycheck.",
    sections: [
      {
        heading: "Marginal Rate vs. Effective Tax Rate",
        body: "Your marginal bracket is the tax rate charged on your next dollar of taxable income (useful when evaluating a raise, bonus, or pre-tax 401(k) contribution). Your effective tax rate is total federal income tax divided by gross income. Because the standard deduction shelters your first dollars at 0% and lower brackets tax intermediate slices at 10% and 12%, your effective rate is always well below your top marginal bracket.",
      },
      {
        heading: "How Annual IRS Indexing Prevents Bracket Creep",
        body: "Before 1985, inflation quietly pushed workers with unchanged real incomes into higher tax brackets—a phenomenon known as bracket creep. Today, the IRS widens bracket thresholds and raises the standard deduction each year using Chained CPI-U. Comparing 2018 through 2027 in the calculator above shows how holding nominal income flat produces a slightly lower federal tax bill each year.",
      },
      {
        heading: "Reading 1913–2027 Historical Top Rates Carefully",
        body: "Headline top rates of 91%–94% in the 1940s and 1950s applied only to taxable incomes worth millions of dollars in modern purchasing power, and the pre-1986 tax code contained far broader deductions and tax shelters. Statutory rates alone overstate how much high earners actually paid as a share of gross income.",
      },
    ],
    takeaway: "Moving into a higher tax bracket can never reduce your take-home pay—only the dollars above the bracket cutoff are taxed at the higher rate.",
    related: [
      { href: "/payroll-tax", label: "Social Security & FICA Payroll Tax" },
      { href: "/spending", label: "Federal Spending / Tax Receipt" },
      { href: "/inflation", label: "U.S. Inflation Calculator (CPI-U)" },
    ],
  },

  "payroll-tax": {
    eyebrow: "Economic Context · Tool #10",
    title: "How Social Security Caps, Medicare Surtaxes, and SECA Work",
    lead: "Unlike the progressive federal income tax, FICA payroll taxes start on your very first dollar of earned wages with no standard deduction—making payroll taxes the largest federal tax bill for many low- and middle-income workers.",
    sections: [
      {
        heading: "The Regressive Social Security Cap vs. Uncapped Medicare",
        body: "Social Security's 6.2% OASDI tax applies only up to the annual SSA Contribution and Benefit Base ($184,500 in 2026; $192,300 in 2027), which rises with the national average wage index. Wages above that cap owe 0% OASDI. Medicare's 1.45% Hospital Insurance tax has no wage cap, and high earners pay an extra 0.9% Additional Medicare surtax above statutory thresholds ($200,000 Single / $250,000 Married Filing Jointly) that are not indexed for inflation.",
      },
      {
        heading: "Why Self-Employed Filers Multiply Earnings by 92.35%",
        body: "W-2 employees do not pay FICA on the 7.65% matching share their employer sends to Treasury. To mirror that treatment under Schedule SE, self-employed workers multiply net business earnings by 92.35% (1 − 0.0765) before applying the combined 15.3% SECA rate, and then deduct half of their self-employment tax when calculating Adjusted Gross Income (AGI).",
      },
      {
        heading: "Statutory Split vs. Economic Incidence",
        body: "Although payroll stubs split 7.65% to the worker and 7.65% to the employer, empirical labor economics research generally finds that workers bear most of the employer half indirectly through slightly lower pre-tax wages—meaning total labor-tax wedge is closer to 15.3% below the cap.",
      },
    ],
    takeaway: "For W-2 workers earning above the SSA wage base, take-home pay jumps by 6.2% mid-year once cumulative wages cross the annual Social Security cap.",
    related: [
      { href: "/tax-brackets", label: "Federal Income Tax Brackets" },
      { href: "/spending", label: "Federal Spending / Tax Receipt" },
      { href: "/inflation", label: "U.S. Inflation Calculator (CPI-U)" },
    ],
  },
};