export type ExplainerSection = {
  heading: string;
  body: string;
};

export type RelatedLink = {
  href: string;
  label: string;
};

export type ToolExplainerEntry = {
  eyebrow: string;
  title: string;
  lead: string;
  sections: ExplainerSection[];
  takeaway: string;
  related: RelatedLink[];
};

export const fiscalExplainers: Record<string, ToolExplainerEntry> = {
  "household-debt": {
    eyebrow: "Economic Context · Tool #02",
    title: "How to Interpret National Debt per Household",
    lead: "Dividing multi-trillion-dollar federal borrowing by U.S. households translates an abstract macro stock into an intuitive benchmark—provided it is read as a scaling metric rather than a literal household bill.",
    sections: [
      {
        heading: "Gross Federal Debt vs. Debt Held by the Public",
        body: "Treasury's daily 'Debt to the Penny' statement reports two totals. Gross federal debt combines Treasury securities sold to investors with intragovernmental holdings—mostly non-marketable obligations credited to Social Security and Medicare trust funds. Debt held by the public excludes those internal accounts and is the measure economists use to evaluate federal borrowing in credit markets.",
      },
      {
        heading: "Why Sovereign Debt Differs from a Household Mortgage",
        body: "Unlike a family mortgage with a fixed payoff date, the federal government has an indefinite lifespan, taxes a growing national economy, and issues debt denominated in its own currency. Treasury routinely rolls maturing bills and bonds into new securities rather than paying principal down to zero.",
      },
      {
        heading: "What the Per-Household Metric Actually Signals",
        body: "While no household receives an invoice for its per-capita share, the debt stock still creates real fiscal trade-offs through annual interest payments. Higher debt-per-household paired with higher interest rates absorbs a larger slice of federal tax revenue that could otherwise fund programs or lower future tax burdens.",
      },
    ],
    takeaway: "Use debt per household as a quick scale check alongside Debt-to-GDP and annual interest outlays, which measure repayment capacity directly.",
    related: [
      { href: "/debt-to-gdp", label: "U.S. Debt-to-GDP Ratio" },
      { href: "/interest", label: "Interest on the National Debt" },
      { href: "/deficit", label: "Federal Deficit & Surplus History" },
    ],
  },

  "debt-to-gdp": {
    eyebrow: "Economic Context · Tool #01",
    title: "Why Economists Measure Debt Relative to GDP",
    lead: "A $35 trillion debt means something very different in a $30 trillion economy than in a $5 trillion economy. Scaling federal debt by nominal GDP compares what the government owes against the annual economic output that supports its tax base.",
    sections: [
      {
        heading: "The Debt-Dynamics Equation",
        body: "The trajectory simulator above applies the standard macroeconomic law of motion: b(t+1) = b(t) / (1 + g) + d, where b is the debt-to-GDP ratio, g is annual nominal GDP growth (real growth plus inflation), and d is the total federal deficit as a share of GDP. When nominal GDP grows faster than debt accumulates, the ratio can decline even without running a budget surplus.",
      },
      {
        heading: "The Debt-Stabilizing Deficit",
        body: "Holding the debt-to-GDP ratio flat requires keeping total deficits at or below b × g / (1 + g). At roughly 120% debt-to-GDP and 4.5% nominal GDP growth, the ratio stabilizes near a 5.2% deficit; sustained deficits above that threshold push the ratio steadily higher toward a larger long-run steady state.",
      },
      {
        heading: "Historical Precedent: Post-WWII Deleveraging",
        body: "U.S. federal debt exceeded 100% of GDP at the end of World War II, then fell below 35% by the 1970s. That decline was driven far less by budget surpluses than by strong postwar nominal GDP growth outpacing modest annual deficits—a dynamic that becomes harder to repeat when interest rates rise and aging demographics push baseline deficits higher.",
      },
    ],
    takeaway: "Debt sustainability depends on the gap between deficits and nominal growth—not just the headline dollar total of the national debt.",
    related: [
      { href: "/deficit", label: "Federal Deficit & Surplus History" },
      { href: "/interest", label: "Interest on the National Debt" },
      { href: "/", label: "National Debt per Household" },
    ],
  },

  spending: {
    eyebrow: "Economic Context · Tool #03",
    title: "Mandatory Outlays, Discretionary Budgets, and Net Interest",
    lead: "The federal budget is not voted on from scratch each year. Understanding how every $100 of federal spending is split requires separating automatic statutory programs from annual Congressional appropriations.",
    sections: [
      {
        heading: "Mandatory vs. Discretionary Spending",
        body: "Roughly two-thirds of federal outlays are mandatory—governed by permanent eligibility formulas rather than annual appropriations bills. Social Security, Medicare, Medicaid, and income security programs grow automatically as beneficiaries retire or healthcare costs rise. Discretionary spending, which Congress sets each fiscal year, covers national defense alongside education, transportation, justice, and scientific research.",
      },
      {
        heading: "Why Net Interest Is the Fastest-Growing Slice",
        body: "Net interest on the national debt cannot be deferred without default. As the federal debt stock expanded and average Treasury yields rose from near-zero pandemic lows, debt servicing moved from a secondary budget line into one of the largest single uses of federal tax dollars—comparable to or exceeding national defense.",
      },
      {
        heading: "How the Taxpayer Receipt Allocation Works",
        body: "In practice, federal general revenues are pooled rather than earmarked line by line (apart from dedicated payroll trust funds). Multiplying your personal federal income tax by each budget function's share of total net outlays shows the exact proportional breakdown of where federal spending flows.",
      },
    ],
    takeaway: "Social Security, major health programs, defense, and net interest together account for the vast majority of every federal dollar spent.",
    related: [
      { href: "/tax-brackets", label: "Federal Income Tax Brackets" },
      { href: "/defense", label: "Defense Spending Share" },
      { href: "/interest", label: "Interest on the National Debt" },
    ],
  },

  interest: {
    eyebrow: "Economic Context · Tool #04",
    title: "What Drives Interest Costs on the National Debt",
    lead: "Annual federal interest outlays are the product of two moving variables: the total stock of outstanding Treasury securities and the weighted average interest rate paid across bills, notes, and bonds.",
    sections: [
      {
        heading: "Why Interest Costs Lag Rate Hikes",
        body: "When the Federal Reserve raises short-term rates, federal interest expenses do not jump overnight. Only maturing Treasury bills, newly issued deficit debt, and floating-rate notes reprice immediately. Multi-year notes and 10- to 30-year bonds locked in at 1%–2% during 2020–2021 roll over gradually over several years, pushing average borrowing costs up well after policy rates peak.",
      },
      {
        heading: "BEA Gross Interest vs. Treasury Net Interest",
        body: "This page tracks Bureau of Economic Analysis (NIPA) gross federal interest payments on a seasonally adjusted annual basis, which includes interest credited to intragovernmental trust funds. Treasury budget tables report 'net interest,' which subtracts trust-fund interest credits and interest earned by the government—explaining why BEA gross figures run higher than OMB budget net interest.",
      },
      {
        heading: "Fiscal Crowd-Out Risk",
        body: "Because interest payments buy no public infrastructure, defense capability, or social insurance benefits, a rising interest share squeezes discretionary priorities and compounds future deficits whenever the government borrows to pay existing interest.",
      },
    ],
    takeaway: "Watch both the total debt stock and the average maturity rollover rate—even steady interest rates keep lifting debt service as older low-yield bonds expire.",
    related: [
      { href: "/debt-to-gdp", label: "U.S. Debt-to-GDP Ratio" },
      { href: "/deficit", label: "Federal Deficit & Surplus History" },
      { href: "/spending", label: "Federal Spending / Tax Receipt" },
    ],
  },

  defense: {
    eyebrow: "Economic Context · Tool #06",
    title: "Measuring Defense Spending: Dollars vs. Economic Share",
    lead: "National defense outlays look dramatically different depending on the denominator. Nominal defense budgets sit near historic dollar highs, yet defense absorbs a much smaller share of the U.S. economy than during the Cold War.",
    sections: [
      {
        heading: "Share of GDP vs. Share of the Federal Budget",
        body: "During the Korean War, Vietnam War, and 1980s defense buildup, military spending ranged between 6% and 14% of GDP. Today it sits near 3% of GDP. Its share of total federal spending fell even more sharply—not because military budgets shrank in nominal dollars, but because Social Security, Medicare, Medicaid, and interest outlays expanded far faster over the past five decades.",
      },
      {
        heading: "What Budget Function 050 Includes—and Excludes",
        body: "Official 'National Defense' (OMB Budget Function 050) covers Department of Defense military operations, procurement, personnel, R&D, and atomic energy defense activities at the Department of Energy. It excludes Veterans Affairs healthcare and pensions (Function 700), Homeland Security, and the portion of federal debt interest attributable to past wars.",
      },
      {
        heading: "Discretionary Budget Dominance",
        body: "Even though defense represents roughly a seventh of total federal spending, it accounts for nearly half of all discretionary funds appropriated annually by Congress—making it a central focus of every federal appropriations debate.",
      },
    ],
    takeaway: "Always check whether a defense headline cites nominal dollars, share of GDP, or share of discretionary spending—each answers a different fiscal question.",
    related: [
      { href: "/spending", label: "Federal Spending / Tax Receipt" },
      { href: "/deficit", label: "Federal Deficit & Surplus History" },
      { href: "/debt-to-gdp", label: "U.S. Debt-to-GDP Ratio" },
    ],
  },

  deficit: {
    eyebrow: "Economic Context · Tool #07",
    title: "Deficits, Surpluses, and the Business Cycle",
    lead: "The federal deficit is an annual flow—the gap between outlays and receipts in a single fiscal year (October 1 through September 30)—whereas the national debt is the cumulative stock of past deficits minus surpluses.",
    sections: [
      {
        heading: "Why Nominal Dollar Comparisons Mislead",
        body: "A $50 billion deficit in FY 1943 looks tiny next to a $1.8 trillion deficit today until you adjust for inflation and economic size. In FY 1943, federal borrowing reached nearly 30% of U.S. GDP—roughly double the FY 2020 pandemic shock as a share of the economy. Comparing fiscal years in constant CPI-U dollars and percent of GDP removes price-level distortion.",
      },
      {
        heading: "Automatic Stabilizers During Recessions",
        body: "Deficits expand sharply during downturns even without new legislation. When layoffs rise and corporate profits drop, income and payroll tax receipts fall automatically while spending on unemployment insurance, SNAP, and Medicaid increases. Conversely, strong labor markets and capital gains booms—such as the late 1990s—boost receipts and shrink deficits.",
      },
      {
        heading: "Structural vs. Cyclical Deficits",
        body: "Economists separate temporary recession-driven deficits from structural deficits that persist even at low unemployment. Recent U.S. deficits exceeding 5%–6% of GDP during full-employment expansions reflect a structural gap driven by demographic entitlement growth, tax policy, and higher interest costs.",
      },
    ],
    takeaway: "Deficit as a percentage of GDP is the cleanest yardstick for comparing fiscal stress across wars, recessions, and economic expansions.",
    related: [
      { href: "/debt-to-gdp", label: "U.S. Debt-to-GDP Ratio" },
      { href: "/interest", label: "Interest on the National Debt" },
      { href: "/spending", label: "Federal Spending / Tax Receipt" },
    ],
  },
};