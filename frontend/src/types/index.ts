/**
 * TypeScript types for the Lender Matching Platform
 */

// ============== Application Types ==============

export interface Guarantor {
  id?: string;
  first_name: string;
  last_name: string;
  ownership_percentage?: number;
  fico_score?: number;
  is_homeowner: boolean;
  is_us_citizen: boolean;
  has_bankruptcy: boolean;
  years_since_bankruptcy?: number;
  has_foreclosure: boolean;
  has_repossession: boolean;
  has_judgments: boolean;
  has_tax_liens: boolean;
  revolving_credit_limit?: number;
  revolving_credit_used?: number;
}

export interface Application {
  id?: string;
  business_name: string;
  business_dba?: string;
  industry: string;
  industry_code?: string;
  business_state: string;
  business_city?: string;
  years_in_business: number;
  annual_revenue?: number;
  business_entity_type?: string;
  paynet_score?: number;
  has_comparable_credit: boolean;
  comparable_credit_amount?: number;
  loan_amount: number;
  term_months: number;
  equipment_type?: string;
  equipment_description?: string;
  equipment_age_years?: number;
  equipment_cost?: number;
  down_payment?: number;
  status?: string;
  guarantors: Guarantor[];
  created_at?: string;
  updated_at?: string;
}

export interface ApplicationSummary {
  id: string;
  business_name: string;
  industry: string;
  loan_amount: number;
  status: string;
  created_at: string;
}

// ============== Lender Types ==============

export interface ProgramCriterion {
  id?: string;
  program_id?: string;
  criteria_type: string;
  operator: string;
  value: unknown;
  is_required: boolean;
  priority: number;
  failure_message?: string;
}

export interface GeographicRestriction {
  id?: string;
  state_code: string;
  restriction_type: string;
}

export interface IndustryRestriction {
  id?: string;
  industry_name: string;
  industry_code?: string;
  restriction_type: string;
}

export interface LenderProgram {
  id?: string;
  lender_id?: string;
  name: string;
  description?: string;
  tier?: string;
  rate_type?: string;
  base_rate?: number;
  min_amount?: number;
  max_amount?: number;
  min_term_months?: number;
  max_term_months?: number;
  is_active: boolean;
  criteria: ProgramCriterion[];
  geographic_restrictions: GeographicRestriction[];
  industry_restrictions: IndustryRestriction[];
}

export interface Lender {
  id?: string;
  name: string;
  contact_email?: string;
  contact_phone?: string;
  notes?: string;
  is_active: boolean;
  programs: LenderProgram[];
  created_at?: string;
  updated_at?: string;
}

export interface LenderSummary {
  id: string;
  name: string;
  is_active: boolean;
  programs: {
    id: string;
    name: string;
    tier?: string;
    rate_type?: string;
    min_amount?: number;
    max_amount?: number;
    is_active: boolean;
  }[];
}

// ============== Match Types ==============

export interface CriteriaDetail {
  id: string;
  criteria_type: string;
  criteria_label?: string;
  passed: boolean;
  required_value: unknown;
  actual_value: unknown;
  message?: string;
}

export interface MatchResult {
  id: string;
  application_id: string;
  program_id: string;
  lender_name: string;
  program_name: string;
  is_eligible: boolean;
  fit_score?: number;
  summary?: string;
  criteria_details: CriteriaDetail[];
  created_at: string;
}

export interface MatchingResponse {
  application_id: string;
  total_programs: number;
  eligible_count: number;
  ineligible_count: number;
  results: {
    id: string;
    lender_name: string;
    program_name: string;
    is_eligible: boolean;
    fit_score?: number;
    summary?: string;
  }[];
}

export interface MatchingDetailResponse {
  application_id: string;
  eligible: MatchResult[];
  ineligible: MatchResult[];
}

// ============== Form State Types ==============

export interface ApplicationFormData {
  // Step 1: Business Info
  business_name: string;
  industry: string;
  business_state: string;
  years_in_business: number;
  annual_revenue: number;
  
  // Step 2: Guarantor Info
  guarantor_first_name: string;
  guarantor_last_name: string;
  fico_score: number;
  is_homeowner: boolean;
  is_us_citizen: boolean;
  has_bankruptcy: boolean;
  years_since_bankruptcy: number;
  has_foreclosure: boolean;
  has_judgments: boolean;
  has_tax_liens: boolean;
  
  // Step 3: Business Credit
  paynet_score: number;
  has_comparable_credit: boolean;
  comparable_credit_amount: number;
  
  // Step 4: Loan Request
  loan_amount: number;
  term_months: number;
  equipment_type: string;
  equipment_age_years: number;
}
