/** Help-center content for the RD Income Limit Package Generator. */

export type HelpBlock =
  | { t: 'p'; text: string }
  | { t: 'h'; text: string }
  | { t: 'ol' | 'ul'; items: string[] }
  | { t: 'tip'; text: string }
  | { t: 'table'; head: string[]; rows: string[][] };

export interface HelpGroup {
  id: string;
  title: string;
}

export interface HelpArticle {
  id: string;
  title: string;
  /** Id of the {@link HelpGroup} this article lives in. */
  group: string;
  blocks: HelpBlock[];
}

export interface ReleaseNote {
  version: string;
  date: string;
  items: string[];
}

export const HELP_GROUPS: HelpGroup[] = [
  { id: 'start', title: 'Getting Started' },
  { id: 'buildings', title: 'Building & Voyager Mapping' },
  { id: 'income', title: 'Income Limits & Package' },
  { id: 'trouble', title: 'Troubleshooting' },
];

/** Articles listed on the Help home page, in order. */
export const HOME_ARTICLE_IDS = [
  'how-to-use',
  'list-buildings',
  'fetch-county',
  'map-voyager',
  'populate',
  'generate',
];

export const HELP_ARTICLES: HelpArticle[] = [
  {
    id: 'how-to-use',
    title: 'How to Use This Tool',
    group: 'start',
    blocks: [
      {
        t: 'p',
        text:
          'This tool imports compliance buildings, fills county and HUD fields, maps Voyager metro names from the RD ' +
          'Filter Sheet, assigns RD income limit codes, loads 2020–2026 limits from the consolidated master and exports a ' +
          'Voyager SQL package (.pkg). Complete each step in order. The status bar at the bottom shows progress.',
      },
      {
        t: 'ol',
        items: [
          'List Building Details — select your compliance Excel files or a folder (.zip). Building rows appear in the table.',
          'Fetch County / HUD — auto-fetches county and HUD area data from the web for each building.',
          'Map Voyager (Filter) — maps Voyager filter values to RD codes using the master sheet. Review the table before continuing.',
          'Open the Income Limits & Package tab.',
          'Populate Template — loads RD income limits from the master (2020–2026). Cross-check amounts against your PDF once before generating.',
          'Generate Package — creates and downloads the Voyager SQL package (.pkg).',
        ],
      },
      {
        t: 'tip',
        text: 'Master workbooks download from SharePoint on first use. Sign in to Microsoft 365 on this PC.',
      },
    ],
  },
  {
    id: 'workflow',
    title: 'Workflow Overview',
    group: 'start',
    blocks: [
      { t: 'p', text: 'Buildings → Fetch County / HUD → Map Voyager → Income Limits tab → Populate → Generate Package.' },
      { t: 'p', text: 'Do one step at a time and check the table after each step before you continue.' },
      {
        t: 'tip',
        text:
          'Multiple metro areas? Use the RD Code dropdown on the Income Limits & Package tab to preview limit rows for ' +
          'one code at a time.',
      },
    ],
  },
  {
    id: 'building-table',
    title: 'Building / County Table',
    group: 'buildings',
    blocks: [
      { t: 'p', text: 'Each imported building is one row. You can click a cell to correct a value.' },
      {
        t: 'table',
        head: ['Column', 'Meaning'],
        rows: [
          ['Address', 'Street address.'],
          ['City', 'City.'],
          ['State Code', 'Two-letter state (example: CA).'],
          ['ZIP', 'ZIP code.'],
          ['County Name', 'County for the property.'],
          ['County Town', 'Town name used for mapping (the tool may fill this for you).'],
          ['HUD Area Name', 'HUD area for the address.'],
          ['Voyager HUD Area', 'Name used in Voyager (from Filter.xlsx).'],
          ['RD Code', 'Eight-character RD prefix code that selects this building’s income limits.'],
        ],
      },
      {
        t: 'p',
        text: 'Use the State and RD Code dropdowns and the Search box above the table to narrow the list.',
      },
    ],
  },
  {
    id: 'list-buildings',
    title: 'List Building Details',
    group: 'buildings',
    blocks: [
      {
        t: 'p',
        text:
          'Click List Building Details and choose your compliance workbooks (.xlsx, .xls) or a .zip of a folder. ' +
          'Each workbook must contain a “Building Info” sheet with Building Address, City, State and ZIP.',
      },
      { t: 'p', text: 'When the import finishes the banner shows “Buildings Listed.” and the rows appear in the table.' },
    ],
  },
  {
    id: 'fetch-county',
    title: 'Fetch County / HUD',
    group: 'buildings',
    blocks: [
      {
        t: 'p',
        text: 'Looks up the county and HUD area for every building from the web and fills the table.',
      },
      {
        t: 'ul',
        items: [
          'Wait until the status bar says the task is complete.',
          'If a HUD field stays blank, check the address or type the value into the table.',
        ],
      },
    ],
  },
  {
    id: 'map-voyager',
    title: 'Map Voyager (Filter)',
    group: 'buildings',
    blocks: [
      {
        t: 'p',
        text: 'Sets the Voyager HUD Area and the RD Code for each row using the SharePoint RD Filter Sheet.',
      },
      {
        t: 'ul',
        items: [
          'NOT FOUND — fix the county, city or County Town, then click Map Voyager (Filter) again.',
          'After mapping, the RD Code filter shows only unique buildings by default.',
        ],
      },
    ],
  },
  {
    id: 'populate',
    title: 'Populate Template',
    group: 'income',
    blocks: [
      {
        t: 'p',
        text:
          'On the Income Limits & Package tab, Populate Template loads the 2020–2026 RD income limits from the ' +
          'consolidated master for your mapped buildings.',
      },
      {
        t: 'ul',
        items: [
          'Pick an RD Code from the dropdown to preview the limit rows for that code.',
          'Cross-check the amounts against your PDF once before generating the package.',
        ],
      },
    ],
  },
  {
    id: 'rent-table',
    title: 'Reading the Income Limit Table',
    group: 'income',
    blocks: [
      {
        t: 'p',
        text: 'The table lists one row per year with the effective and expiration dates, the metro area and the income limits by household size.',
      },
      {
        t: 'table',
        head: ['Column', 'Meaning'],
        rows: [['1 Person Limit … 8 Person Limit', 'Income limit for a household of that size (CLIMIT1 … CLIMIT8).']],
      },
      { t: 'p', text: 'The header row stays in place while you scroll. Scroll sideways to see every column.' },
    ],
  },
  {
    id: 'generate',
    title: 'Generate Package',
    group: 'income',
    blocks: [
      {
        t: 'p',
        text: 'Creates and downloads ss_RD_Insert_Income_Limits.pkg with the wlinclimit / wlinclimitdet rows for Voyager.',
      },
      {
        t: 'ul',
        items: [
          'If the tool says to run Populate first, click Populate Template and try again.',
          'Sections that cannot be exported are reported in the warning banner.',
        ],
      },
    ],
  },
  {
    id: 'clear-list',
    title: 'Clear List',
    group: 'income',
    blocks: [
      { t: 'p', text: 'Clear List erases all building and income limit data from the current session so you can start over.' },
    ],
  },
  {
    id: 'messages',
    title: 'When Something Looks Wrong',
    group: 'trouble',
    blocks: [
      {
        t: 'table',
        head: ['What you see', 'What to do'],
        rows: [
          ['NOT FOUND', 'Fix county, city or County Town, then click Map Voyager (Filter) again.'],
          ['DUPLICATE INC LIMIT (yellow row)', 'Two buildings share the same RD Code. Fix the mapping before exporting.'],
          ['Blank HUD fields', 'Check the address, run Fetch County / HUD again, or type the missing value in the table.'],
          ['“Run Populate Template first”', 'Click Populate Template on the Income Limits & Package tab, then try again.'],
          ['API offline (status bar)', 'The backend service is not running. Start it and refresh the page.'],
        ],
      },
    ],
  },
];

export const RELEASE_NOTES: ReleaseNote[] = [
  {
    version: 'Current',
    date: '09-Dec-2026',
    items: [
      'New Help center (this window) — replaces the Instructions tab.',
      'Compliance Manager look and feel, header and Yardi V logo.',
      'Readable income limit headings (for example “1 Person Limit”) with a fixed header row.',
      'State and RD Code filters moved next to the search box.',
    ],
  },
];
