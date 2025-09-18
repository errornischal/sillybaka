import React from 'react';
import { X, Edit, Shield, Calendar, DollarSign, User, Phone, MapPin, CreditCard } from 'lucide-react';

const PolicyDetails = ({ policy, onClose, onEdit }) => {
  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR'
    }).format(amount || 0);
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    return new Date(dateString).toLocaleDateString('en-IN');
  };

  const getStatusBadge = (status) => {
    const statusColors = {
      'Inforce': 'bg-green-100 text-green-800',
      'Lapse': 'bg-red-100 text-red-800',
      'Pure Lapse': 'bg-yellow-100 text-yellow-800',
      'Paid Up': 'bg-blue-100 text-blue-800',
      'Unknown': 'bg-gray-100 text-gray-800'
    };

    return (
      <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${statusColors[status] || statusColors['Unknown']}`}>
        {status}
      </span>
    );
  };

  const getPaymentModeLabel = (mode) => {
    const modeLabels = {
      'Y': 'Yearly',
      'HY': 'Half-Yearly',
      'Q': 'Quarterly',
      'M': 'Monthly'
    };
    return modeLabels[mode] || mode;
  };

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div className="relative top-10 mx-auto p-5 border w-11/12 max-w-4xl shadow-lg rounded-md bg-white">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-3">
            <div className="p-2 bg-blue-100 rounded-lg">
              <Shield className="h-6 w-6 text-blue-600" />
            </div>
            <div>
              <h3 className="text-xl font-bold text-gray-900">Policy Details</h3>
              <p className="text-sm text-gray-600">{policy.policy_no}</p>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <button
              onClick={onEdit}
              className="inline-flex items-center px-3 py-2 border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
            >
              <Edit className="h-4 w-4 mr-2" />
              Edit
            </button>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600"
            >
              <X className="h-6 w-6" />
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main Information */}
          <div className="lg:col-span-2 space-y-6">
            {/* Basic Information */}
            <div className="bg-gray-50 rounded-lg p-4">
              <h4 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                <User className="h-5 w-5 mr-2" />
                Basic Information
              </h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-600">Insuree Name</label>
                  <p className="mt-1 text-sm text-gray-900">{policy.insuree_name}</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-600">Date of Birth</label>
                  <p className="mt-1 text-sm text-gray-900">{formatDate(policy.dob)}</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-600">Mobile Number</label>
                  <p className="mt-1 text-sm text-gray-900 flex items-center">
                    {policy.mobile_no ? (
                      <>
                        <Phone className="h-4 w-4 mr-1" />
                        {policy.mobile_no}
                      </>
                    ) : 'N/A'}
                  </p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-600">Nominee</label>
                  <p className="mt-1 text-sm text-gray-900">{policy.nominee || 'N/A'}</p>
                </div>
              </div>
              {policy.address && (
                <div className="mt-4">
                  <label className="block text-sm font-medium text-gray-600">Address</label>
                  <p className="mt-1 text-sm text-gray-900 flex items-start">
                    <MapPin className="h-4 w-4 mr-1 mt-0.5 flex-shrink-0" />
                    {policy.address}
                  </p>
                </div>
              )}
            </div>

            {/* Policy Details */}
            <div className="bg-gray-50 rounded-lg p-4">
              <h4 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                <Shield className="h-5 w-5 mr-2" />
                Policy Details
              </h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-600">Sum Assured</label>
                  <p className="mt-1 text-lg font-semibold text-gray-900">{formatCurrency(policy.sum_assured)}</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-600">Premium</label>
                  <p className="mt-1 text-lg font-semibold text-gray-900">{formatCurrency(policy.premium)}</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-600">Payment Mode</label>
                  <p className="mt-1 text-sm text-gray-900">{getPaymentModeLabel(policy.payment_mode)}</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-600">Status</label>
                  <div className="mt-1">{getStatusBadge(policy.status)}</div>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-600">Plan</label>
                  <p className="mt-1 text-sm text-gray-900">{policy.plan || 'N/A'}</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-600">Plan Number</label>
                  <p className="mt-1 text-sm text-gray-900">{policy.plan_no || 'N/A'}</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-600">Term</label>
                  <p className="mt-1 text-sm text-gray-900">{policy.term ? `${policy.term} years` : 'N/A'}</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-600">Paying Term</label>
                  <p className="mt-1 text-sm text-gray-900">{policy.paying_term ? `${policy.paying_term} years` : 'N/A'}</p>
                </div>
              </div>
            </div>

            {/* Date Information */}
            <div className="bg-gray-50 rounded-lg p-4">
              <h4 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                <Calendar className="h-5 w-5 mr-2" />
                Important Dates
              </h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-600">Date of Commencement</label>
                  <p className="mt-1 text-sm text-gray-900">{formatDate(policy.doc)}</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-600">Premium Paid Date</label>
                  <p className="mt-1 text-sm text-gray-900">{formatDate(policy.premium_paid_date)}</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-600">Due Date</label>
                  <p className="mt-1 text-sm text-gray-900">{formatDate(policy.due_date)}</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-600">Maturity Date</label>
                  <p className="mt-1 text-sm text-gray-900">{formatDate(policy.maturity_date)}</p>
                </div>
              </div>
            </div>

            {/* Agent Information */}
            {(policy.agent_code || policy.agent_name || policy.branch) && (
              <div className="bg-gray-50 rounded-lg p-4">
                <h4 className="text-lg font-semibold text-gray-900 mb-4">Agent Information</h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-600">Agent Code</label>
                    <p className="mt-1 text-sm text-gray-900">{policy.agent_code || 'N/A'}</p>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-600">Agent Name</label>
                    <p className="mt-1 text-sm text-gray-900">{policy.agent_name || 'N/A'}</p>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-600">Branch</label>
                    <p className="mt-1 text-sm text-gray-900">{policy.branch || 'N/A'}</p>
                  </div>
                </div>
              </div>
            )}

            {/* Loan Information */}
            {(policy.loan_balance > 0 || policy.available_loan > 0) && (
              <div className="bg-gray-50 rounded-lg p-4">
                <h4 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                  <CreditCard className="h-5 w-5 mr-2" />
                  Loan Information
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-600">Available Loan</label>
                    <p className="mt-1 text-lg font-semibold text-green-600">{formatCurrency(policy.available_loan)}</p>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-600">Current Loan Balance</label>
                    <p className="mt-1 text-lg font-semibold text-red-600">{formatCurrency(policy.loan_balance)}</p>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-600">Date of Loan</label>
                    <p className="mt-1 text-sm text-gray-900">{formatDate(policy.date_of_loan)}</p>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-600">Interest Rate</label>
                    <p className="mt-1 text-sm text-gray-900">{policy.loan_interest_rate}%</p>
                  </div>
                  {policy.loan_interest > 0 && (
                    <>
                      <div>
                        <label className="block text-sm font-medium text-gray-600">Accrued Interest</label>
                        <p className="mt-1 text-sm text-red-600">{formatCurrency(policy.loan_interest)}</p>
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-600">Total with Interest</label>
                        <p className="mt-1 text-lg font-semibold text-red-600">{formatCurrency(policy.total_loan_with_interest)}</p>
                      </div>
                    </>
                  )}
                </div>
              </div>
            )}

            {/* Remarks */}
            {policy.remarks && (
              <div className="bg-gray-50 rounded-lg p-4">
                <h4 className="text-lg font-semibold text-gray-900 mb-2">Remarks</h4>
                <p className="text-sm text-gray-700">{policy.remarks}</p>
              </div>
            )}
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Summary Card */}
            <div className="bg-blue-50 rounded-lg p-4">
              <h4 className="text-lg font-semibold text-blue-900 mb-4">Summary</h4>
              <div className="space-y-3">
                <div className="flex justify-between">
                  <span className="text-sm text-blue-700">Premium Paid</span>
                  <span className="text-sm font-medium text-blue-900">{policy.installments_paid || 0}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-blue-700">Total Premium</span>
                  <span className="text-sm font-medium text-blue-900">{formatCurrency(policy.total_premium_paid)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-blue-700">Accrued Bonus</span>
                  <span className="text-sm font-medium text-blue-900">{formatCurrency(policy.accrued_bonus)}</span>
                </div>
                {policy.late_fine > 0 && (
                  <div className="flex justify-between">
                    <span className="text-sm text-red-700">Late Fine</span>
                    <span className="text-sm font-medium text-red-900">{formatCurrency(policy.late_fine)}</span>
                  </div>
                )}
              </div>
            </div>

            {/* Photo */}
            {policy.photo_url && (
              <div className="bg-gray-50 rounded-lg p-4">
                <h4 className="text-lg font-semibold text-gray-900 mb-2">Photo</h4>
                <img
                  src={policy.photo_url}
                  alt="Policy holder"
                  className="w-full h-48 object-cover rounded-md"
                  onError={(e) => {
                    e.target.style.display = 'none';
                  }}
                />
              </div>
            )}

            {/* Meta Information */}
            <div className="bg-gray-50 rounded-lg p-4">
              <h4 className="text-lg font-semibold text-gray-900 mb-2">Meta Information</h4>
              <div className="space-y-2 text-sm text-gray-600">
                <div>
                  <span className="font-medium">Created:</span> {formatDate(policy.created_at)}
                </div>
                <div>
                  <span className="font-medium">Updated:</span> {formatDate(policy.updated_at)}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PolicyDetails;