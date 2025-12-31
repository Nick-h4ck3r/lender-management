import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { applicationsApi } from '../api/client';
import { QuestionMarkCircleIcon } from '@heroicons/react/24/solid';

const US_STATES = [
  'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA', 'HI', 'ID', 'IL', 'IN', 'IA', 
  'KS', 'KY', 'LA', 'ME', 'MD', 'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ',
  'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC', 'SD', 'TN', 'TX', 'UT', 'VT',
  'VA', 'WA', 'WV', 'WI', 'WY'
];

const INDUSTRIES = [
  'Construction', 'Manufacturing', 'Transportation', 'Trucking', 'Healthcare', 'Medical',
  'Dental', 'Veterinary', 'Restaurant', 'Retail', 'Wholesale', 'Agriculture', 'Landscaping',
  'Automotive Repair', 'Waste Management', 'Cleaning Services', 'Machine Shop', 'Printing',
  'Technology', 'Professional Services', 'Other'
];

const EQUIPMENT_TYPES = [
  'Construction Equipment', 'Heavy Machinery', 'CNC Machine', 'Manufacturing Equipment',
  'Medical Equipment', 'Dental Equipment', 'Class 8 Truck', 'Medium Duty Truck', 'Trailer',
  'Forklift', 'Commercial Vehicle', 'Restaurant Equipment', 'Agricultural Equipment',
  'Landscaping Equipment', 'Cleaning Equipment', 'Other'
];

// Validation rules
type ValidationRule = {
  required?: boolean;
  minLength?: number;
  min?: number;
  max?: number;
  message?: string;
};

type ValidationRules = {
  [key: string]: ValidationRule;
};

const validationRules: ValidationRules = {
  business_name: { required: true, minLength: 2, message: 'Business name is required (min 2 characters)' },
  industry: { required: true, message: 'Please select an industry' },
  business_state: { required: true, message: 'Please select a state' },
  years_in_business: { required: true, min: 0, message: 'Years in business must be 0 or more' },
  guarantor_first_name: { required: true, minLength: 2, message: 'First name is required (min 2 characters)' },
  guarantor_last_name: { required: true, minLength: 2, message: 'Last name is required (min 2 characters)' },
  fico_score: { required: true, min: 300, max: 850, message: 'FICO score must be between 300 and 850' },
  loan_amount: { required: true, min: 10000, message: 'Loan amount must be at least $10,000' },
};

// Validate a single field
function validateField(name: string, value: unknown): string | null {
  const rule = validationRules[name];
  if (!rule) return null;

  const strValue = String(value || '');
  const numValue = typeof value === 'number' ? value : parseFloat(strValue) || 0;

  if (rule.required) {
    if (strValue.trim() === '' || (typeof value === 'number' && value === 0 && name !== 'years_in_business')) {
      return rule.message || `${name.replace(/_/g, ' ')} is required`;
    }
  }

  if (rule.minLength && strValue.length < rule.minLength) {
    return rule.message || `Minimum ${rule.minLength} characters required`;
  }

  if (rule.min !== undefined && numValue < rule.min) {
    return rule.message || `Minimum value is ${rule.min}`;
  }

  if (rule.max !== undefined && numValue > rule.max) {
    return rule.message || `Maximum value is ${rule.max}`;
  }

  return null;
}

// Get all step fields
function getStepFields(step: number): string[] {
  switch (step) {
    case 1: return ['business_name', 'industry', 'business_state', 'years_in_business'];
    case 2: return ['guarantor_first_name', 'guarantor_last_name', 'fico_score'];
    case 3: return []; // No required fields on step 3
    case 4: return ['loan_amount'];
    default: return [];
  }
}

export default function NewApplicationPage() {
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [touched, setTouched] = useState<Record<string, boolean>>({});
  const [errors, setErrors] = useState<Record<string, string | null>>({});
  
  const [formData, setFormData] = useState({
    // Business Info
    business_name: '',
    industry: '',
    business_state: '',
    years_in_business: 0,
    annual_revenue: 0,
    
    // Guarantor Info
    guarantor_first_name: '',
    guarantor_last_name: '',
    fico_score: 700,
    is_homeowner: false,
    is_us_citizen: true,
    has_bankruptcy: false,
    years_since_bankruptcy: 0,
    has_foreclosure: false,
    has_judgments: false,
    has_tax_liens: false,
    revolving_credit_limit: 0,
    revolving_credit_used: 0,
    
    // Business Credit
    paynet_score: 0,
    has_comparable_credit: false,
    comparable_credit_amount: 0,
    
    // Loan Request
    loan_amount: 50000,
    term_months: 48,
    equipment_type: '',
    equipment_age_years: 0,
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value, type } = e.target;
    const checked = (e.target as HTMLInputElement).checked;
    
    const newValue = type === 'checkbox' ? checked : type === 'number' ? parseFloat(value) || 0 : value;
    
    setFormData(prev => ({
      ...prev,
      [name]: newValue
    }));

    // Validate on change if field was already touched
    if (touched[name]) {
      const fieldError = validateField(name, newValue);
      setErrors(prev => ({ ...prev, [name]: fieldError }));
    }
  };

  const handleBlur = (e: React.FocusEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value, type } = e.target;
    const checked = (e.target as HTMLInputElement).checked;
    const actualValue = type === 'checkbox' ? checked : type === 'number' ? parseFloat(value) || 0 : value;
    
    // Mark field as touched
    setTouched(prev => ({ ...prev, [name]: true }));
    
    // Validate field
    const fieldError = validateField(name, actualValue);
    setErrors(prev => ({ ...prev, [name]: fieldError }));
  };

  const validateStep = (stepNumber: number): boolean => {
    const fields = getStepFields(stepNumber);
    let isValid = true;
    const newErrors: Record<string, string | null> = {};
    const newTouched: Record<string, boolean> = {};

    fields.forEach(field => {
      const value = formData[field as keyof typeof formData];
      const fieldError = validateField(field, value);
      newErrors[field] = fieldError;
      newTouched[field] = true;
      if (fieldError) isValid = false;
    });

    setErrors(prev => ({ ...prev, ...newErrors }));
    setTouched(prev => ({ ...prev, ...newTouched }));
    return isValid;
  };

  const handleSubmit = async () => {
    // Validate all required fields
    if (!validateStep(1) || !validateStep(2) || !validateStep(4)) {
      setError('Please fix the validation errors before submitting');
      return;
    }

    try {
      setSubmitting(true);
      setError(null);
      
      const application = await applicationsApi.create({
        business_name: formData.business_name,
        industry: formData.industry,
        business_state: formData.business_state,
        years_in_business: formData.years_in_business,
        annual_revenue: formData.annual_revenue,
        paynet_score: formData.paynet_score || undefined,
        has_comparable_credit: formData.has_comparable_credit,
        comparable_credit_amount: formData.comparable_credit_amount || undefined,
        loan_amount: formData.loan_amount,
        term_months: formData.term_months,
        equipment_type: formData.equipment_type,
        equipment_age_years: formData.equipment_age_years,
        guarantors: [{
          first_name: formData.guarantor_first_name,
          last_name: formData.guarantor_last_name,
          ownership_percentage: 100,
          fico_score: formData.fico_score,
          is_homeowner: formData.is_homeowner,
          is_us_citizen: formData.is_us_citizen,
          has_bankruptcy: formData.has_bankruptcy,
          years_since_bankruptcy: formData.years_since_bankruptcy || undefined,
          has_foreclosure: formData.has_foreclosure,
          has_repossession: false,
          has_judgments: formData.has_judgments,
          has_tax_liens: formData.has_tax_liens,
          revolving_credit_limit: formData.revolving_credit_limit || undefined,
          revolving_credit_used: formData.revolving_credit_used || undefined,
        }]
      });
      
      // Run matching immediately
      await applicationsApi.runMatching(application.id!);
      
      navigate(`/applications/${application.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to submit application');
    } finally {
      setSubmitting(false);
    }
  };

  const nextStep = () => {
    if (validateStep(step)) {
      setStep(s => Math.min(s + 1, 4));
    }
  };
  
  const prevStep = () => setStep(s => Math.max(s - 1, 1));

  // Helper to get input class with error state
  const getInputClass = (fieldName: string) => {
    const hasError = touched[fieldName] && errors[fieldName];
    return `form-input ${hasError ? 'form-input-error' : ''}`;
  };

  const getSelectClass = (fieldName: string) => {
    const hasError = touched[fieldName] && errors[fieldName];
    return `form-select ${hasError ? 'form-input-error' : ''}`;
  };

  // Select all text on focus for number inputs
  const handleFocus = (e: React.FocusEvent<HTMLInputElement>) => {
    e.target.select();
  };

  // Field error component
  const FieldError = ({ fieldName }: { fieldName: string }) => {
    if (!touched[fieldName] || !errors[fieldName]) return null;
    return <div className="form-error">{errors[fieldName]}</div>;
  };

  // Form label with optional required asterisk and help tooltip
  const FormLabel = ({ 
    children, 
    required, 
    help 
  }: { 
    children: React.ReactNode; 
    required?: boolean; 
    help?: string;
  }) => (
    <label className="form-label">
      {children}
      {required && <span className="required">*</span>}
      {help && (
        <span className="help-icon" data-tooltip={help}>
          <QuestionMarkCircleIcon className="w-4 h-4" />
        </span>
      )}
    </label>
  );

  return (
    <div className="fade-in">
      <h1 className="mb-xl">New Loan Application</h1>
      
      {/* Progress Indicator */}
      <div className="card mb-xl" style={{ padding: '1.5rem' }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1.5rem', width: '100%' }}>
          {['Business Info', 'Guarantor Info', 'Business Credit', 'Loan Request'].map((label, i) => {
            const isActive = step === i + 1;
            const isCompleted = step > i + 1;
            return (
              <div key={i} style={{ 
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: '0.75rem',
                opacity: step >= i + 1 ? 1 : 0.4 
              }}>
                <div style={{
                  width: '2.5rem',
                  height: '2.5rem',
                  borderRadius: '50%',
                  background: isCompleted ? 'hsl(142 71% 45%)' : isActive ? 'hsl(var(--foreground))' : 'hsl(var(--secondary))',
                  color: isActive ? 'hsl(var(--background))' : 'hsl(var(--foreground))',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontWeight: 600,
                  fontSize: '0.875rem'
                }}>
                  {isCompleted ? '✓' : i + 1}
                </div>
                <div style={{ 
                  fontSize: '0.875rem', 
                  fontWeight: 500, 
                  textAlign: 'center',
                  color: isActive ? 'hsl(var(--foreground))' : 'hsl(var(--muted-foreground))'
                }}>{label}</div>
              </div>
            );
          })}
        </div>
      </div>

      {error && (
        <div className="card mb-lg" style={{ background: 'var(--color-error-bg)', borderColor: 'var(--color-error)' }}>
          <span className="text-error">{error}</span>
        </div>
      )}

      <div className="card">
        {step === 1 && (
          <>
            <h3 className="mb-lg">Business Information</h3>
            <div className="form-row">
              <div className="form-group">
                <FormLabel required>Business Name</FormLabel>
                <input
                  type="text"
                  name="business_name"
                  value={formData.business_name}
                  onChange={handleChange}
                  onBlur={handleBlur}
                  className={getInputClass('business_name')}
                  placeholder="Enter business name"
                />
                <FieldError fieldName="business_name" />
              </div>
              <div className="form-group">
                <FormLabel required>Industry</FormLabel>
                <select
                  name="industry"
                  value={formData.industry}
                  onChange={handleChange}
                  onBlur={handleBlur}
                  className={getSelectClass('industry')}
                >
                  <option value="">Select industry</option>
                  {INDUSTRIES.map(ind => (
                    <option key={ind} value={ind}>{ind}</option>
                  ))}
                </select>
                <FieldError fieldName="industry" />
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <FormLabel required>Business State</FormLabel>
                <select
                  name="business_state"
                  value={formData.business_state}
                  onChange={handleChange}
                  onBlur={handleBlur}
                  className={getSelectClass('business_state')}
                >
                  <option value="">Select state</option>
                  {US_STATES.map(st => (
                    <option key={st} value={st}>{st}</option>
                  ))}
                </select>
                <FieldError fieldName="business_state" />
              </div>
              <div className="form-group">
                <FormLabel required help="How long has this business been operating?">Years in Business</FormLabel>
                <input
                  type="number"
                  name="years_in_business"
                  value={formData.years_in_business}
                  onChange={handleChange}
                  onBlur={handleBlur}
                  onFocus={handleFocus}
                  className={getInputClass('years_in_business')}
                  min="0"
                />
                <FieldError fieldName="years_in_business" />
              </div>
            </div>
            <div className="form-group">
              <FormLabel help="Total revenue for the last 12 months">Annual Revenue ($)</FormLabel>
              <input
                type="number"
                name="annual_revenue"
                value={formData.annual_revenue}
                onChange={handleChange}
                onFocus={handleFocus}
                className="form-input"
                min="0"
                step="10000"
              />
            </div>
          </>
        )}

        {step === 2 && (
          <>
            <h3 className="mb-lg">Personal Guarantor Information</h3>
            <div className="form-row">
              <div className="form-group">
                <FormLabel required>First Name</FormLabel>
                <input
                  type="text"
                  name="guarantor_first_name"
                  value={formData.guarantor_first_name}
                  onChange={handleChange}
                  onBlur={handleBlur}
                  className={getInputClass('guarantor_first_name')}
                />
                <FieldError fieldName="guarantor_first_name" />
              </div>
              <div className="form-group">
                <FormLabel required>Last Name</FormLabel>
                <input
                  type="text"
                  name="guarantor_last_name"
                  value={formData.guarantor_last_name}
                  onChange={handleChange}
                  onBlur={handleBlur}
                  className={getInputClass('guarantor_last_name')}
                />
                <FieldError fieldName="guarantor_last_name" />
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <FormLabel required help="Credit score between 300-850">FICO Score</FormLabel>
                <input
                  type="number"
                  name="fico_score"
                  value={formData.fico_score}
                  onChange={handleChange}
                  onBlur={handleBlur}
                  onFocus={handleFocus}
                  className={getInputClass('fico_score')}
                  min="300"
                  max="850"
                />
                <FieldError fieldName="fico_score" />
              </div>
              <div className="form-group">
                <FormLabel help="Total available credit on revolving accounts">Revolving Credit Limit ($)</FormLabel>
                <input
                  type="number"
                  name="revolving_credit_limit"
                  value={formData.revolving_credit_limit}
                  onChange={handleChange}
                  onFocus={handleFocus}
                  className="form-input"
                  min="0"
                />
              </div>
            </div>
            <div className="form-group">
              <FormLabel help="Current balance on revolving accounts">Revolving Credit Used ($)</FormLabel>
              <input
                type="number"
                name="revolving_credit_used"
                value={formData.revolving_credit_used}
                onChange={handleChange}
                onFocus={handleFocus}
                className="form-input"
                min="0"
              />
            </div>
            <div className="checkbox-group" style={{ marginTop: '1.5rem' }}>
              <label className="form-checkbox">
                <input
                  type="checkbox"
                  name="is_homeowner"
                  checked={formData.is_homeowner}
                  onChange={handleChange}
                />
                Homeowner
              </label>
              <label className="form-checkbox">
                <input
                  type="checkbox"
                  name="is_us_citizen"
                  checked={formData.is_us_citizen}
                  onChange={handleChange}
                />
                US Citizen
              </label>
              <label className="form-checkbox">
                <input
                  type="checkbox"
                  name="has_bankruptcy"
                  checked={formData.has_bankruptcy}
                  onChange={handleChange}
                />
                Bankruptcy History
              </label>
              <label className="form-checkbox">
                <input
                  type="checkbox"
                  name="has_foreclosure"
                  checked={formData.has_foreclosure}
                  onChange={handleChange}
                />
                Foreclosure History
              </label>
              <label className="form-checkbox">
                <input
                  type="checkbox"
                  name="has_judgments"
                  checked={formData.has_judgments}
                  onChange={handleChange}
                />
                Judgment History
              </label>
              <label className="form-checkbox">
                <input
                  type="checkbox"
                  name="has_tax_liens"
                  checked={formData.has_tax_liens}
                  onChange={handleChange}
                />
                Tax Liens
              </label>
            </div>
            {formData.has_bankruptcy && (
              <div className="form-group">
                <FormLabel help="Years since bankruptcy was discharged">Years Since Bankruptcy Discharge</FormLabel>
                <input
                  type="number"
                  name="years_since_bankruptcy"
                  value={formData.years_since_bankruptcy}
                  onChange={handleChange}
                  onFocus={handleFocus}
                  className="form-input"
                  min="0"
                />
              </div>
            )}
          </>
        )}

        {step === 3 && (
          <>
            <h3 className="mb-lg">Business Credit Information</h3>
            <div className="form-group">
              <FormLabel help="Business credit score from PayNet (0-999). Leave at 0 if unavailable.">PayNet Score</FormLabel>
              <input
                type="number"
                name="paynet_score"
                value={formData.paynet_score}
                onChange={handleChange}
                onFocus={handleFocus}
                className="form-input"
                min="0"
                max="999"
              />
            </div>
            <div className="checkbox-group">
              <label className="form-checkbox">
                <input
                  type="checkbox"
                  name="has_comparable_credit"
                  checked={formData.has_comparable_credit}
                  onChange={handleChange}
                />
                Has Comparable Business Credit History
              </label>
            </div>
            {formData.has_comparable_credit && (
              <div className="form-group">
                <FormLabel help="Total amount of previous business loans or credit lines paid as agreed">Comparable Credit Amount ($)</FormLabel>
                <input
                  type="number"
                  name="comparable_credit_amount"
                  value={formData.comparable_credit_amount}
                  onChange={handleChange}
                  onFocus={handleFocus}
                  className="form-input"
                  min="0"
                />
              </div>
            )}
          </>
        )}

        {step === 4 && (
          <>
            <h3 className="mb-lg">Loan Request Details</h3>
            <div className="form-row">
              <div className="form-group">
                <FormLabel required help="Minimum loan amount is $10,000">Loan Amount ($)</FormLabel>
                <input
                  type="number"
                  name="loan_amount"
                  value={formData.loan_amount}
                  onChange={handleChange}
                  onBlur={handleBlur}
                  onFocus={handleFocus}
                  className={getInputClass('loan_amount')}
                  min="10000"
                  step="1000"
                />
                <FieldError fieldName="loan_amount" />
              </div>
              <div className="form-group">
                <FormLabel required>Term (Months)</FormLabel>
                <select
                  name="term_months"
                  value={formData.term_months}
                  onChange={handleChange}
                  className="form-select"
                >
                  <option value={24}>24 months</option>
                  <option value={36}>36 months</option>
                  <option value={48}>48 months</option>
                  <option value={60}>60 months</option>
                </select>
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <FormLabel>Equipment Type</FormLabel>
                <select
                  name="equipment_type"
                  value={formData.equipment_type}
                  onChange={handleChange}
                  className="form-select"
                >
                  <option value="">Select equipment type</option>
                  {EQUIPMENT_TYPES.map(eq => (
                    <option key={eq} value={eq}>{eq}</option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <FormLabel help="Enter 0 for new equipment">Equipment Age (Years)</FormLabel>
                <input
                  type="number"
                  name="equipment_age_years"
                  value={formData.equipment_age_years}
                  onChange={handleChange}
                  onFocus={handleFocus}
                  className="form-input"
                  min="0"
                />
              </div>
            </div>
          </>
        )}

        <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '2rem' }}>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={prevStep}
            disabled={step === 1}
          >
            ← Previous
          </button>
          {step < 4 ? (
            <button type="button" className="btn btn-primary" onClick={nextStep}>
              Next →
            </button>
          ) : (
            <button
              type="button"
              className="btn btn-success btn-lg"
              onClick={handleSubmit}
              disabled={submitting}
            >
              {submitting ? 'Submitting...' : 'Submit & Match'}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
