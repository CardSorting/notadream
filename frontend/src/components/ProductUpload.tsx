'use client';

import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';

interface MockupTemplate {
  id: string;
  name: string;
  category: 'apparel' | 'accessories';
  template_type: string;
  color?: string;
  size?: string;
  credit_cost: number;
  preview_image?: string;
  description: string;
}

interface MockupRequest {
  id: string;
  status: string;
  mockup_url: string | null;
  error_message: string | null;
  created_at: string;
  template: MockupTemplate;
}

interface ProductUploadProps {
  templates: MockupTemplate[];
  selectedTemplates: string[];
  selectedCategory: 'apparel' | 'accessories';
  uploadedFile: File | null;
  uploadedUrl: string;
  isLoading: boolean;
  error: string | null;
  requests: MockupRequest[];
  userBalance: number;
  onFileUpload: (file: File, url: string) => void;
  onTemplateToggle: (templateId: string) => void;
  onSubmit: () => void;
  onBackToCatalog: () => void;
}

const ProductUpload: React.FC<ProductUploadProps> = ({
  templates,
  selectedTemplates,
  selectedCategory,
  uploadedFile,
  uploadedUrl,
  isLoading,
  error,
  requests,
  userBalance,
  onFileUpload,
  onTemplateToggle,
  onSubmit,
  onBackToCatalog
}) => {
  const onDrop = useCallback((acceptedFiles: File[]) => {
    const file = acceptedFiles[0];
    if (file) {
      const url = URL.createObjectURL(file);
      onFileUpload(file, url);
    }
  }, [onFileUpload]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.gif', '.webp']
    },
    multiple: false,
    maxSize: 10 * 1024 * 1024 // 10MB
  });

  return (
    <div className="max-w-7xl mx-auto py-8 px-4">
      {/* Header */}
      <div className="mb-8">
        <button
          onClick={onBackToCatalog}
          className="flex items-center space-x-2 text-blue-600 hover:text-blue-700 mb-4"
        >
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
          </svg>
          <span>Back to Product Catalog</span>
        </button>
        
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Create Your Mockups</h1>
        <p className="text-gray-600">Upload your design and customize your products</p>
      </div>

      <div className="flex gap-8">
        {/* Main content area */}
        <div className="flex-1">
          <div className="bg-white rounded-lg shadow-sm border p-8 mb-8">
            {/* Upload Area */}
            <div className="mb-8">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Upload Your Design</h2>
              
              <div
                {...getRootProps()}
                className={`border-2 border-dashed rounded-lg p-12 text-center cursor-pointer transition-colors ${
                  isDragActive 
                    ? 'border-blue-400 bg-blue-50' 
                    : 'border-gray-300 hover:border-gray-400'
                }`}
              >
                <input {...getInputProps()} />
                
                {uploadedUrl ? (
                  <div className="space-y-4">
                    <img 
                      src={uploadedUrl} 
                      alt="Uploaded design" 
                      className="max-w-full max-h-80 mx-auto rounded-lg shadow-md"
                    />
                    <div className="text-center">
                      <p className="text-lg font-medium text-gray-900 mb-1">{uploadedFile?.name}</p>
                      <p className="text-sm text-gray-500">Click or drag to replace</p>
                    </div>
                  </div>
                ) : (
                  <div className="space-y-6">
                    <div className="w-20 h-20 bg-gray-100 rounded-full mx-auto flex items-center justify-center">
                      <svg className="w-10 h-10 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                      </svg>
                    </div>
                    <div>
                      <p className="text-2xl font-semibold text-gray-900 mb-2">
                        {isDragActive ? 'Drop your design here' : 'Upload your design'}
                      </p>
                      <p className="text-gray-600 mb-4">
                        Drag and drop your image file here, or click to browse
                      </p>
                      <div className="inline-flex items-center space-x-1 text-sm text-gray-500">
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                        </svg>
                        <span>PNG, JPG, GIF up to 10MB</span>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Error display */}
            {error && (
              <div className="mb-6 bg-red-50 border border-red-200 rounded-lg p-4">
                <div className="flex items-center space-x-2">
                  <svg className="w-5 h-5 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  <span className="text-red-800">{error}</span>
                </div>
              </div>
            )}
          </div>

          {/* Recent requests */}
          {requests.length > 0 && (
            <div className="bg-white rounded-lg shadow-sm border p-8">
              <h2 className="text-xl font-semibold text-gray-900 mb-6">Your Recent Mockups</h2>
              
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {requests.slice(0, 6).map((request) => (
                  <div key={request.id} className="border rounded-lg overflow-hidden hover:shadow-md transition-shadow">
                    {request.mockup_url ? (
                      <img 
                        src={request.mockup_url} 
                        alt="Generated mockup"
                        className="w-full h-48 object-cover"
                      />
                    ) : (
                      <div className="w-full h-48 bg-gray-100 flex items-center justify-center">
                        <div className="text-center">
                          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-2"></div>
                          <span className="text-sm text-gray-500">Processing...</span>
                        </div>
                      </div>
                    )}
                    
                    <div className="p-4">
                      <h3 className="font-medium text-gray-900 mb-1">{request.template.name}</h3>
                      <p className="text-sm text-gray-500 mb-3">
                        {request.template.template_type.replace('_', ' ')}
                        {request.template.color && ` • ${request.template.color}`}
                      </p>
                      
                      <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                        request.status === 'completed' 
                          ? 'bg-green-100 text-green-800'
                          : request.status === 'failed'
                          ? 'bg-red-100 text-red-800'
                          : 'bg-yellow-100 text-yellow-800'
                      }`}>
                        {request.status.replace('_', ' ').toUpperCase()}
                      </span>
                      
                      {request.error_message && (
                        <p className="text-xs text-red-600 mt-2">{request.error_message}</p>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Sidebar for mockup creation */}
        <div className="w-80 bg-white rounded-lg border shadow-sm p-6 h-fit sticky top-8">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Selected Products</h3>
          
          {selectedTemplates.length === 0 ? (
            <div className="text-center py-8">
              <div className="w-16 h-16 bg-gray-100 rounded-full mx-auto mb-4 flex items-center justify-center">
                <svg className="w-8 h-8 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" />
                </svg>
              </div>
              <p className="text-gray-500 text-sm">No products selected</p>
              <button
                onClick={onBackToCatalog}
                className="mt-3 text-blue-600 hover:text-blue-700 text-sm font-medium"
              >
                Browse Products
              </button>
            </div>
          ) : (
            <>
              {/* Selected products list */}
              <div className="space-y-3 mb-6 max-h-60 overflow-y-auto">
                {templates.filter(t => selectedTemplates.includes(t.id)).map((template) => (
                  <div key={template.id} className="flex items-center space-x-3 p-3 bg-gray-50 rounded-lg">
                    {template.preview_image ? (
                      <img 
                        src={template.preview_image} 
                        alt={template.name}
                        className="w-12 h-12 object-cover rounded"
                      />
                    ) : (
                      <div className="w-12 h-12 bg-gray-200 rounded flex items-center justify-center">
                        <svg className="w-6 h-6 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                        </svg>
                      </div>
                    )}
                    
                    <div className="flex-1 min-w-0">
                      <h4 className="font-medium text-gray-900 text-sm truncate">{template.name}</h4>
                      <p className="text-xs text-gray-500">
                        {template.template_type.replace('_', ' ')}
                      </p>
                      <p className="text-xs font-medium text-blue-600">
                        {template.credit_cost} credits
                      </p>
                    </div>
                    
                    <button
                      onClick={() => onTemplateToggle(template.id)}
                      className="text-gray-400 hover:text-red-500"
                    >
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                      </svg>
                    </button>
                  </div>
                ))}
              </div>

              {/* Order summary */}
              <div className="border-t pt-4 mb-6">
                <div className="flex justify-between items-center mb-2">
                  <span className="text-sm text-gray-600">Items:</span>
                  <span className="text-sm font-medium">{selectedTemplates.length}</span>
                </div>
                <div className="flex justify-between items-center mb-4">
                  <span className="font-medium text-gray-900">Total Cost:</span>
                  <span className="font-bold text-lg text-blue-600">
                    {templates.filter(t => selectedTemplates.includes(t.id)).reduce((sum, t) => sum + t.credit_cost, 0)} credits
                  </span>
                </div>
                <div className="flex justify-between items-center text-sm text-gray-600">
                  <span>Your Balance:</span>
                  <span className="font-medium">{userBalance} credits</span>
                </div>
              </div>

              {/* Action buttons */}
              <div className="space-y-3">
                <button
                  onClick={onBackToCatalog}
                  className="w-full px-4 py-2 text-blue-600 border border-blue-600 rounded-lg hover:bg-blue-50 text-sm font-medium"
                >
                  Add More Products
                </button>
                
                <button
                  onClick={onSubmit}
                  disabled={!uploadedFile || selectedTemplates.length === 0 || isLoading}
                  className={`w-full px-4 py-3 rounded-lg font-medium ${
                    !uploadedFile || selectedTemplates.length === 0 || isLoading
                      ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                      : 'bg-blue-600 hover:bg-blue-700 text-white'
                  }`}
                >
                  {isLoading ? (
                    <div className="flex items-center justify-center space-x-2">
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                      <span>Creating...</span>
                    </div>
                  ) : (
                    'Create Mockups'
                  )}
                </button>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
};

export default ProductUpload;