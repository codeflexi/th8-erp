// English version of content.th.js. Keep the same order and number of items in both files.
export const LAYERS = [
  {
    name: 'Strategy and finance',
    ask: 'How is today’s work affecting profit and cash?',
    agents: ['Explain whether price, volume or cost moved the profit', 'Simulate a promotion before it is approved', 'Point out products and customers with shrinking margins'],
    data: 'Sales, cost per SKU, discounts, budget',
    decide: 'Executives and finance',
    measure: 'Gross profit against plan, in baht',
  },
  {
    name: 'Sales, production and stock planning',
    ask: 'Can stock and capacity support the sales plan?',
    agents: ['Draft the forecast and flag changes from the last round', 'Compare the sales plan with capacity and materials', 'Propose reorder points and safety stock per SKU'],
    data: 'Sales history, stock, incoming POs, BOM, lead times',
    decide: 'Planning manager with sales',
    measure: 'Forecast accuracy and cash tied up in stock',
  },
  {
    name: 'Daily operations',
    ask: 'What is stuck today, and what should we do about it?',
    agents: ['Check orders with missing data or not enough stock', 'Propose options for shortages, such as split delivery or a transfer', 'Compare purchase orders with contracts before money goes out'],
    data: 'Orders, stock by lot, purchase orders, receipts, invoices',
    decide: 'Team leads, within their approval limits',
    measure: 'Fill rate, value of expired goods, and money held back',
  },
  {
    name: 'Customers and service',
    ask: 'What did we promise customers, and are we keeping it?',
    agents: ['Find answers in contracts and SOPs, with the source', 'Warn about deliveries close to their deadline', 'Draft customer updates for staff to check before sending'],
    data: 'Contracts, SOPs, delivery status, contact history',
    decide: 'Service team and account owner',
    measure: 'On-time in-full delivery and customer response time',
  },
]

export const ENGINE = [
  ['Context', 'One shared meaning for products, customers, lots and contracts'],
  ['Rules', 'Versioned, owned, and tested before they go live'],
  ['Agents', 'Read, prepare and propose options, but never decide'],
  ['People decide', 'An authorised person approves or rejects, with a reason'],
  ['Control', 'Permissions, approval gates and a central log before posting'],
]

export const DNA = [
  ['TH', 'Think Human First', 'Start with the people and the real steps, then choose where AI should help'],
  ['AI', 'Act with Integration', 'Connect to the accounting and warehouse systems in use, so approved proposals can become real transactions'],
  ['LA', 'Learn & Adapt', 'Keep the reasons people reject a proposal, and use them to improve the rules'],
  ['ND', 'Nurture with Data', 'Measure before and after with the same numbers. If it does not pay off, stop'],
]

// steps: [step name, what happens]
export const FLOWS = [
  {
    tab: 'Idea to market',
    steps: [['Idea', 'Turn market needs into a brief'], ['Design', 'Formula, drawings and prototype'], ['Costing', 'Based on the current BOM'], ['Licensing', 'Thai FDA, halal or other required standards'], ['Launch', 'Open the SKU and start selling']],
    ai: 'Compiles the brief, and warns when cost exceeds target or a licence is about to expire',
    human: 'The product manager approves the formula, cost and launch date',
    kpi: 'Time from idea to launch, and actual cost against target',
  },
  {
    tab: 'Lead to contract',
    steps: [['Capture', 'From web, social page and sales team'], ['Qualify', 'Compare with the right customer profile'], ['Quote', 'Use the latest price and cost'], ['Negotiate', 'Keep every version of the price'], ['Sign', 'Open the new customer in the system']],
    ai: 'Drafts the quotation and flags lines below the margin threshold',
    human: 'The sales manager approves discounts within their limit',
    kpi: 'Win rate, and gross profit per quotation',
  },
  {
    tab: 'Order to cash',
    steps: [['Order', 'LINE, web or sales team'], ['Check', 'Credit limit and stock that can be promised'], ['Deliver', 'Pick by FEFO and issue the delivery note'], ['Bill', 'Issue the invoice and tax invoice'], ['Collect', 'Match the payment and clear the debt']],
    ai: 'Reads orders, proposes options for shortages, and matches payment slips to invoices',
    human: 'Sales chooses how to deliver, and accounting decides on amounts that do not match',
    kpi: 'Fill rate and days to collect',
  },
  {
    tab: 'Plan to produce',
    steps: [['Demand', 'Actual orders and forecast'], ['Schedule', 'Materials and machine capacity'], ['Produce', 'Release job orders and record output'], ['Inspect', 'Pass, fail or rework'], ['Store', 'Receive goods by lot']],
    ai: 'Drafts the production schedule and warns about materials that will run short',
    human: 'The plant manager releases job orders, and QC decides inspection results',
    kpi: 'Waste, jobs finished to plan, and machine downtime',
  },
  {
    tab: 'Procure to pay',
    steps: [['Request', 'With a budget and a reason'], ['Order', 'Compare the price with the contract'], ['Receive', 'Count and record the lot'], ['Check bill', 'Match PO, receipt and invoice'], ['Pay', 'Schedule the payment and record it']],
    ai: 'Runs the three-way match and attaches evidence for price differences or duplicate bills',
    human: 'Someone with the approval limit, and never the person who made the request',
    kpi: 'Money held back, and time from bill to payment',
  },
  {
    tab: 'Incident to resolution',
    steps: [['Log', 'Email, web or machine'], ['Prioritise', 'By impact and SLA'], ['Diagnose', 'Search manuals and past cases'], ['Fix', 'Record time and spare parts'], ['Close', 'The customer confirms the result']],
    ai: 'Sorts the case and suggests a fix with its source',
    human: 'The team lead confirms severity and closure',
    kpi: 'Time to resolve, and cases past their SLA',
  },
  {
    tab: 'Hire to retire',
    steps: [['Recruit', 'Post the job and collect applications'], ['Onboard', 'Contract, equipment and system access'], ['Payroll', 'Attendance, overtime and benefits'], ['Develop', 'Training and appraisal'], ['Leave', 'Return equipment and close access']],
    ai: 'Summarises documents against set criteria and flags unusual working hours',
    human: 'HR and line managers make every decision about people',
    kpi: 'Time to fill a position, and payroll errors',
  },
  {
    tab: 'Financial close',
    steps: [['Collect', 'Sales, purchases and bank'], ['Reconcile', 'Bank against general ledger'], ['Adjust', 'Accruals and depreciation'], ['Consolidate', 'Remove intercompany items'], ['Report', 'Statements and commentary']],
    ai: 'Matches entries and drafts explanations of differences from budget',
    human: 'The accounting manager approves adjustments and statements',
    kpi: 'Days to close, and unreconciled items',
  },
]
