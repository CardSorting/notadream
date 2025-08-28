'use client';

import React, { useState } from 'react';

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

interface ProductCatalogProps {
  templates: MockupTemplate[];
  selectedTemplates: string[];
  selectedCategory?: 'apparel' | 'accessories' | 'all';
  onTemplateToggle: (templateId: string) => void;
  onCategoryChange?: (category: 'apparel' | 'accessories') => void;
  onContinue: () => void;
  userBalance: number;
}

const ProductCatalog: React.FC<ProductCatalogProps> = ({
  templates,
  selectedTemplates,
  selectedCategory,
  onTemplateToggle,
  onCategoryChange,
  onContinue,
  userBalance
}) => {
  const [productTypeFilter, setProductTypeFilter] = useState<string>('all');
  const [sortBy, setSortBy] = useState<'name' | 'type' | 'newest' | 'featured'>('featured');
  const [searchQuery, setSearchQuery] = useState('');

  // Get unique product types for the current category
  const getProductTypes = () => {
    const types = [...new Set(templates.map(t => t.template_type))];
    return types.map(type => ({
      id: type,
      label: type.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase()),
      count: templates.filter(t => t.template_type === type).length
    }));
  };

  const filteredTemplates = templates
    .filter(template => {
      // Filter by search query
      if (searchQuery && !template.name.toLowerCase().includes(searchQuery.toLowerCase()) && 
          !template.template_type.toLowerCase().includes(searchQuery.toLowerCase())) {
        return false;
      }
      // Filter by product type
      if (productTypeFilter === 'all') return true;
      return template.template_type === productTypeFilter;
    })
    .sort((a, b) => {
      if (sortBy === 'name') return a.name.localeCompare(b.name);
      if (sortBy === 'type') return a.template_type.localeCompare(b.template_type);
      if (sortBy === 'newest') return 0; // No created_at field available
      if (sortBy === 'featured') return a.credit_cost - b.credit_cost; // Lower cost = more featured
      return 0;
    });

  return (
    <div className="bg-white min-h-screen">

      {/* Amazon-style search and navigation */}
      <div className="border-b border-gray-200 bg-gray-50 px-4 py-3">
        <div className="max-w-7xl mx-auto">
          {/* Breadcrumb */}
          <div className="flex items-center space-x-1 text-sm text-gray-600 mb-3">
            <span>Home</span>
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
            </svg>
            <span>Mockup Products</span>
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
            </svg>
            <span className="text-orange-600 font-medium">
              All Mockup Products
            </span>
          </div>

          {/* Search bar */}
          <div className="flex gap-4">
            <div className="flex-1 relative">
              <input
                type="text"
                placeholder="Search mockup products..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-l-md focus:outline-none focus:border-orange-500"
              />
              <button className="absolute right-0 top-0 h-full px-4 bg-orange-400 hover:bg-orange-500 text-white rounded-r-md">
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              </button>
            </div>
          </div>
        </div>
      </div>


      <div className="max-w-7xl mx-auto px-4 py-6">
        <div className="flex gap-6">
          {/* Amazon-style left sidebar filters */}
          <div className="w-64 flex-shrink-0">
            <div className="bg-white border border-gray-200 rounded-lg p-4">
              <h3 className="font-bold text-lg mb-4">Refine by</h3>
              
              {/* Sort */}
              <div className="mb-6">
                <h4 className="font-semibold text-sm text-gray-900 mb-2">Sort by</h4>
                <select
                  value={sortBy}
                  onChange={(e) => setSortBy(e.target.value as any)}
                  className="w-full px-3 py-2 border border-gray-300 rounded text-sm"
                >
                  <option value="featured">Featured</option>
                  <option value="name">Name: A to Z</option>
                  <option value="type">Product Type</option>
                  <option value="newest">Newest Arrivals</option>
                </select>
              </div>

              {/* Product Types */}
              <div className="mb-6">
                <h4 className="font-semibold text-sm text-gray-900 mb-3">Product Type</h4>
                <div className="space-y-2">
                  <label className="flex items-center">
                    <input
                      type="radio"
                      name="productType"
                      checked={productTypeFilter === 'all'}
                      onChange={() => setProductTypeFilter('all')}
                      className="w-4 h-4 text-orange-600"
                    />
                    <span className="ml-2 text-sm">All ({templates.length})</span>
                  </label>
                  {getProductTypes().map((type) => (
                    <label key={type.id} className="flex items-center">
                      <input
                        type="radio"
                        name="productType"
                        checked={productTypeFilter === type.id}
                        onChange={() => setProductTypeFilter(type.id)}
                        className="w-4 h-4 text-orange-600"
                      />
                      <span className="ml-2 text-sm">{type.label} ({type.count})</span>
                    </label>
                  ))}
                </div>
              </div>

              {/* Selected Items */}
              {selectedTemplates.length > 0 && (
                <div className="border-t pt-4">
                  <h4 className="font-semibold text-sm text-gray-900 mb-3">
                    Selected ({selectedTemplates.length})
                  </h4>
                  <div className="text-xs text-gray-600 mb-3">
                    Total: {templates.filter(t => selectedTemplates.includes(t.id)).reduce((sum, t) => sum + t.credit_cost, 0)} credits
                  </div>
                  <button
                    onClick={onContinue}
                    className="w-full bg-orange-500 hover:bg-orange-600 text-white px-3 py-2 rounded text-sm font-medium"
                  >
                    Continue to Upload
                  </button>
                </div>
              )}
            </div>
          </div>

          {/* Main content area */}
          <div className="flex-1">
            {/* Results header */}
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-lg font-bold text-gray-900">
                  {filteredTemplates.length} results for "All Mockup Products"
                </h2>
                {searchQuery && (
                  <p className="text-sm text-gray-600">
                    Searching for "{searchQuery}"
                  </p>
                )}
              </div>
              <div className="text-sm text-gray-500">
                1-{Math.min(filteredTemplates.length, 16)} of {filteredTemplates.length} results
              </div>
            </div>

            {/* Amazon-style product grid */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
              {filteredTemplates.map((template) => (
                <div
                  key={template.id}
                  className={`group bg-white border rounded-lg hover:shadow-lg transition-all duration-300 cursor-pointer relative ${
                    selectedTemplates.includes(template.id)
                      ? 'border-orange-500 ring-2 ring-orange-200 shadow-md'
                      : 'border-gray-200 hover:border-orange-300'
                  }`}
                  onClick={() => onTemplateToggle(template.id)}
                >
                  {/* Product Image */}
                  <div className="relative aspect-square bg-gray-50 rounded-t-lg overflow-hidden">
                    {template.preview_image ? (
                      <img 
                        src={template.preview_image} 
                        alt={template.name}
                        className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                      />
                    ) : (
                      <div className="w-full h-full flex items-center justify-center">
                        <div className="w-20 h-20 bg-gradient-to-br from-gray-200 to-gray-300 rounded-lg flex items-center justify-center">
                          <svg className="w-10 h-10 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                          </svg>
                        </div>
                      </div>
                    )}
                    
                    {/* Amazon-style Prime badge for popular items */}
                    {template.credit_cost <= 5 && (
                      <div className="absolute top-2 left-2 bg-orange-500 text-white text-xs px-2 py-1 rounded font-bold">
                        POPULAR
                      </div>
                    )}
                    
                    {/* Selection indicator */}
                    {selectedTemplates.includes(template.id) && (
                      <div className="absolute top-2 right-2 w-7 h-7 bg-orange-500 rounded-full flex items-center justify-center shadow-md">
                        <svg className="w-4 h-4 text-white" fill="currentColor" viewBox="0 0 20 20">
                          <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                        </svg>
                      </div>
                    )}

                    {/* Hover overlay */}
                    <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-10 transition-all duration-300 rounded-t-lg" />
                  </div>

                  {/* Product Details */}
                  <div className="p-4">
                    {/* Product title */}
                    <h3 className="text-sm text-blue-600 hover:text-orange-600 font-medium mb-1 line-clamp-2 cursor-pointer">
                      {template.name}
                    </h3>
                    
                    {/* Product type */}
                    <p className="text-xs text-gray-600 mb-2">
                      {template.template_type.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                    </p>
                    
                    {/* Amazon-style rating stars placeholder */}
                    <div className="flex items-center mb-2">
                      <div className="flex text-yellow-400 text-xs">
                        {'★'.repeat(4)}{'☆'}
                      </div>
                      <span className="text-xs text-gray-500 ml-1">(47)</span>
                    </div>
                    
                    {/* Attributes */}
                    <div className="flex flex-wrap gap-1 mb-3">
                      {template.color && (
                        <span className="px-2 py-0.5 bg-gray-100 text-gray-600 text-xs rounded-full">
                          {template.color}
                        </span>
                      )}
                      {template.size && (
                        <span className="px-2 py-0.5 bg-gray-100 text-gray-600 text-xs rounded-full">
                          {template.size.toUpperCase()}
                        </span>
                      )}
                    </div>

                    {/* Price and add to cart */}
                    <div className="flex items-center justify-between">
                      <div className="flex flex-col">
                        <span className="text-lg font-bold text-gray-900">
                          {template.credit_cost}
                        </span>
                        <span className="text-xs text-gray-500">credits</span>
                      </div>
                      
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          onTemplateToggle(template.id);
                        }}
                        className={`text-xs px-3 py-1.5 rounded-full font-medium transition-colors ${
                          selectedTemplates.includes(template.id)
                            ? 'bg-orange-500 text-white hover:bg-orange-600'
                            : 'bg-yellow-400 text-black hover:bg-yellow-500'
                        }`}
                      >
                        {selectedTemplates.includes(template.id) ? '✓ Added' : 'Add to Cart'}
                      </button>
                    </div>

                    {/* Amazon-style delivery info */}
                    <p className="text-xs text-gray-500 mt-2">
                      Fast processing • Digital delivery
                    </p>
                  </div>
                </div>
              ))}
            </div>

            {filteredTemplates.length === 0 && (
              <div className="text-center py-12">
                <svg className="w-12 h-12 text-gray-400 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.172 16.172a4 4 0 015.656 0M9 12h6m-6-4h6m2 5.291A7.962 7.962 0 0112 15c-2.34 0-4.29-1.009-5.824-2.562M15 6.306a7.962 7.962 0 00-5.824-2.562 7.962 7.962 0 00-5.824 2.562M12 3v3" />
                </svg>
                <p className="text-gray-600">No products found with current filters</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ProductCatalog;