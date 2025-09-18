import React, { useState, useEffect } from 'react';
import { X, Calendar, DollarSign, User, Phone } from 'lucide-react';

const PolicyForm = ({ policy, onSubmit, onClose }) => {
  const [formData, setFormData] = useState({
    policy_no: '',
    insuree_name: '',
    dob: '',
    sum_assured: '',
    premium: '',
    payment_mode: 'M',
    plan: '',
    plan_no: '',
    term: '',
    paying_term: '',
    doc: '',
    premium_paid_date: '',
    mobile_no: '',
    agent_code: '',
    agent_name: '',
    branch: '',
    nominee: '',
    address: '',
    remarks: '',
    loan_balance: '',
    date_of_loan: '',
    loan_interest_rate: '10.0',
    photo_url: ''
  });

  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (policy) {
      // Pre-fill form with existing policy data
      const formattedPolicy = { ...policy };
      
      // Format dates for input fields
      ['dob', 'doc', 'premium_paid_date', 'date_of_loan'].forEach(field => {
        if (formattedPolicy[field]) {
          formattedPolicy[field] = new Date(formattedPolicy[field]).toISOString().split('T')[0];
        }
      });

      setFormData(formattedPolicy);
    }
  }, [policy]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    
    // Clear error when user starts typing
    if (errors[name]) {
      setErrors(prev => ({
        ...prev,
        [name]: ''
      }));
    }
  };

  const validateForm = () => {
    const newErrors = {};

    if (!formData.policy_no.trim()) {
      newErrors.policy_no = 'Policy number is required';
    }

    if (!formData.insuree_name.trim()) {
      newErrors.insuree_name = 'Insuree name is required';
    }

    if (!formData.sum_assured || parseFloat(formData.sum_assured) <= 0) {
      newErrors.sum_assured = 'Sum assured must be greater than 0';
    }

    if (!formData.premium || parseFloat(formData.premium) <= 0) {
      newErrors.premium = 'Premium must be greater than 0';
    }

    if (formData.mobile_no && !/^\d{10}$/.test(formData.mobile_no.replace(/\D/g, ''))) {
      newErrors.mobile_no = 'Mobile number must be 10 digits';
    }

    if (formData.term && parseInt(formData.term) <= 0) {
      newErrors.term = 'Term must be greater than 0';
    }

    if (formData.paying_term && parseInt(formData.paying_term) <= 0) {
      newErrors.paying_term = 'Paying term must be greater than 0';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!validateForm()) {
      return;
    }

    setLoading(true);
    try {
      // Convert string numbers to proper types
      const submitData = {
        ...formData,
        sum_assured: parseFloat(formData.sum_assured) || 0,
        premium: parseFloat(formData.premium) || 0,
        term: parseInt(formData.term) || 0,
        paying_term: parseInt(formData.paying_term) || 0,
        loan_balance: parseFloat(formData.loan_balance) || 0,
        loan_interest_rate: parseFloat(formData.loan_interest_rate) || 10.0
      };

      // Remove empty strings and convert to null for optional fields
      Object.keys(submitData).forEach(key => {
        if (submitData[key] === '') {
          submitData[key] = null;
        }
      });

      await onSubmit(submitData);
    } catch (error) {
      console.error('Error submitting form:', error);
      setErrors({ general: error.response?.data?.detail || 'Failed to save policy' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div className="relative top-20 mx-auto p-5 border w-11/12 max-w-4xl shadow-lg rounded-md bg-white">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-gray-900">
            {policy ? 'Edit Policy' : 'Create New Policy'}
          </h3>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600"
          >
            <X className="h-6 w-6" />
          </button>
        </div>

        {errors.general && (
          <div className="mb-4 rounded-md bg-red-50 p-4">
            <div className="text-sm text-red-700">{errors.general}</div>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Basic Information */}
          <div>
            <h4 className="text-md font-medium text-gray-900 mb-4">Basic Information</h4>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Policy Number *
                </label>
                <input
                  type="text"
                  name="policy_no"
                  value={formData.policy_no}
                  onChange={handleChange}
                  className={`mt-1 block w-full px-3 py-2 border ${
                    errors.policy_no ? 'border-red-300' : 'border-gray-300'
                  } rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm`}
                />
                {errors.policy_no && (
                  <p className="mt-1 text-sm text-red-600">{errors.policy_no}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Insuree Name *
                </label>
                <input
                  type="text"
                  name="insuree_name"
                  value={formData.insuree_name}
                  onChange={handleChange}
                  className={`mt-1 block w-full px-3 py-2 border ${
                    errors.insuree_name ? 'border-red-300' : 'border-gray-300'
                  } rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm`}
                />
                {errors.insuree_name && (
                  <p className="mt-1 text-sm text-red-600">{errors.insuree_name}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Date of Birth
                </label>
                <input
                  type="date"
                  name="dob"
                  value={formData.dob}
                  onChange={handleChange}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Mobile Number
                </label>
                <input
                  type="tel"
                  name="mobile_no"
                  value={formData.mobile_no}
                  onChange={handleChange}
                  className={`mt-1 block w-full px-3 py-2 border ${
                    errors.mobile_no ? 'border-red-300' : 'border-gray-300'
                  } rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm`}
                />
                {errors.mobile_no && (
                  <p className="mt-1 text-sm text-red-600">{errors.mobile_no}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Nominee
                </label>
                <input
                  type="text"
                  name="nominee"
                  value={formData.nominee}
                  onChange={handleChange}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
                />
              </div>
            </div>

            <div className="mt-4">
              <label className="block text-sm font-medium text-gray-700">
                Address
              </label>
              <textarea
                name="address"
                value={formData.address}
                onChange={handleChange}
                rows={3}
                className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
              />
            </div>
          </div>

          {/* Policy Details */}
          <div>
            <h4 className="text-md font-medium text-gray-900 mb-4">Policy Details</h4>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Sum Assured *
                </label>
                <input
                  type="number"
                  name="sum_assured"
                  value={formData.sum_assured}
                  onChange={handleChange}
                  min="0"
                  step="0.01"
                  className={`mt-1 block w-full px-3 py-2 border ${
                    errors.sum_assured ? 'border-red-300' : 'border-gray-300'
                  } rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm`}
                />
                {errors.sum_assured && (
                  <p className="mt-1 text-sm text-red-600">{errors.sum_assured}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Premium *
                </label>
                <input
                  type="number"
                  name="premium"
                  value={formData.premium}
                  onChange={handleChange}
                  min="0"
                  step="0.01"
                  className={`mt-1 block w-full px-3 py-2 border ${
                    errors.premium ? 'border-red-300' : 'border-gray-300'
                  } rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm`}
                />
                {errors.premium && (
                  <p className="mt-1 text-sm text-red-600">{errors.premium}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Payment Mode
                </label>
                <select
                  name="payment_mode"
                  value={formData.payment_mode}
                  onChange={handleChange}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
                >
                  <option value="M">Monthly</option>
                  <option value="Q">Quarterly</option>
                  <option value="HY">Half-Yearly</option>
                  <option value="Y">Yearly</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Plan
                </label>
                <input
                  type="text"
                  name="plan"
                  value={formData.plan}
                  onChange={handleChange}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Plan Number
                </label>
                <input
                  type="text"
                  name="plan_no"
                  value={formData.plan_no}
                  onChange={handleChange}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Term (Years)
                </label>
                <input
                  type="number"
                  name="term"
                  value={formData.term}
                  onChange={handleChange}
                  min="0"
                  className={`mt-1 block w-full px-3 py-2 border ${
                    errors.term ? 'border-red-300' : 'border-gray-300'
                  } rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm`}
                />
                {errors.term && (
                  <p className="mt-1 text-sm text-red-600">{errors.term}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Paying Term (Years)
                </label>
                <input
                  type="number"
                  name="paying_term"
                  value={formData.paying_term}
                  onChange={handleChange}
                  min="0"
                  className={`mt-1 block w-full px-3 py-2 border ${
                    errors.paying_term ? 'border-red-300' : 'border-gray-300'
                  } rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm`}
                />
                {errors.paying_term && (
                  <p className="mt-1 text-sm text-red-600">{errors.paying_term}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Date of Commencement
                </label>
                <input
                  type="date"
                  name="doc"
                  value={formData.doc}
                  onChange={handleChange}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Premium Paid Date
                </label>
                <input
                  type="date"
                  name="premium_paid_date"
                  value={formData.premium_paid_date}
                  onChange={handleChange}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
                />
              </div>
            </div>
          </div>

          {/* Agent Information */}
          <div>
            <h4 className="text-md font-medium text-gray-900 mb-4">Agent Information</h4>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Agent Code
                </label>
                <input
                  type="text"
                  name="agent_code"
                  value={formData.agent_code}
                  onChange={handleChange}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Agent Name
                </label>
                <input
                  type="text"
                  name="agent_name"
                  value={formData.agent_name}
                  onChange={handleChange}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Branch
                </label>
                <input
                  type="text"
                  name="branch"
                  value={formData.branch}
                  onChange={handleChange}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
                />
              </div>
            </div>
          </div>

          {/* Loan Information */}
          <div>
            <h4 className="text-md font-medium text-gray-900 mb-4">Loan Information (Optional)</h4>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Loan Balance
                </label>
                <input
                  type="number"
                  name="loan_balance"
                  value={formData.loan_balance}
                  onChange={handleChange}
                  min="0"
                  step="0.01"
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Date of Loan
                </label>
                <input
                  type="date"
                  name="date_of_loan"
                  value={formData.date_of_loan}
                  onChange={handleChange}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Loan Interest Rate (%)
                </label>
                <input
                  type="number"
                  name="loan_interest_rate"
                  value={formData.loan_interest_rate}
                  onChange={handleChange}
                  min="0"
                  max="100"
                  step="0.1"
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
                />
              </div>
            </div>
          </div>

          {/* Additional Information */}
          <div>
            <h4 className="text-md font-medium text-gray-900 mb-4">Additional Information</h4>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Photo URL
                </label>
                <input
                  type="url"
                  name="photo_url"
                  value={formData.photo_url}
                  onChange={handleChange}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Remarks
                </label>
                <textarea
                  name="remarks"
                  value={formData.remarks}
                  onChange={handleChange}
                  rows={3}
                  className="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500 sm:text-sm"
                />
              </div>
            </div>
          </div>

          {/* Form Actions */}
          <div className="flex justify-end space-x-3 pt-6 border-t">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="px-4 py-2 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? (
                <div className="flex items-center">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                  Saving...
                </div>
              ) : (
                policy ? 'Update Policy' : 'Create Policy'
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default PolicyForm;