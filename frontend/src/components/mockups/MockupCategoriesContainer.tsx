'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { apiService, CategoryOverview, MockupTemplate } from '@/lib/api';
import { useAuth } from '@/contexts/AuthContext';
import MockupCategoriesView from './MockupCategoriesView';

const MockupCategoriesContainer: React.FC = () => {
  const { user, profile, isLoading: authLoading } = useAuth();
  const router = useRouter();
  const [categories, setCategories] = useState<CategoryOverview[]>([]);
  const [allTemplates, setAllTemplates] = useState<MockupTemplate[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<MockupTemplate[]>([]);
  const [showSearchResults, setShowSearchResults] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  // Load categories and all templates
  useEffect(() => {
    const loadCategoriesAndTemplates = async () => {
      try {
        setIsLoading(true);
        
        // Load categories overview
        const categoriesResponse = await apiService.getCategoryOverview();
        const categoriesData = categoriesResponse.data.categories;
        setCategories(categoriesData);

        // Load all templates from all categories for search
        const allTemplatesPromises = categoriesData.map(category => 
          apiService.getTemplatesByParentCategory(category.slug)
        );
        
        const templateResponses = await Promise.all(allTemplatesPromises);
        const combinedTemplates = templateResponses.flatMap(response => response.data.templates);
        setAllTemplates(combinedTemplates);
        
      } catch (err) {
        console.error('Failed to load categories and templates:', err);
      } finally {
        setIsLoading(false);
      }
    };
    
    loadCategoriesAndTemplates();
  }, []);

  // Search functionality
  useEffect(() => {
    if (searchQuery.trim()) {
      const results = allTemplates.filter(template =>
        template.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        template.template_type.toLowerCase().includes(searchQuery.toLowerCase()) ||
        template.template_type_display.toLowerCase().includes(searchQuery.toLowerCase()) ||
        template.category.toLowerCase().includes(searchQuery.toLowerCase())
      );
      setSearchResults(results);
      setShowSearchResults(true);
    } else {
      setSearchResults([]);
      setShowSearchResults(false);
    }
  }, [searchQuery, allTemplates]);

  const handleTemplateClick = (template: MockupTemplate) => {
    router.push(`/mockups/${template.category}?highlight=${template.id}`);
  };

  const handleCategoryClick = (categorySlug: string) => {
    router.push(`/mockups/${categorySlug}`);
  };

  const handleSearchInputChange = (value: string) => {
    setSearchQuery(value);
  };

  // Show loading state while auth is being determined
  if (authLoading) {
    return (
      <MockupCategoriesView
        isAuthenticated={true}
        isLoading={true}
        categories={[]}
        searchQuery=""
        searchResults={[]}
        showSearchResults={false}
        userBalance={0}
        onSearchInputChange={() => {}}
        onTemplateClick={() => {}}
        onCategoryClick={() => {}}
      />
    );
  }

  if (!user) {
    return (
      <MockupCategoriesView
        isAuthenticated={false}
        isLoading={false}
        categories={[]}
        searchQuery=""
        searchResults={[]}
        showSearchResults={false}
        userBalance={0}
        onSearchInputChange={() => {}}
        onTemplateClick={() => {}}
        onCategoryClick={() => {}}
      />
    );
  }

  return (
    <MockupCategoriesView
      isAuthenticated={true}
      isLoading={isLoading}
      categories={categories}
      searchQuery={searchQuery}
      searchResults={searchResults}
      showSearchResults={showSearchResults}
      userBalance={profile?.credit_balance || 0}
      onSearchInputChange={handleSearchInputChange}
      onTemplateClick={handleTemplateClick}
      onCategoryClick={handleCategoryClick}
    />
  );
};

export default MockupCategoriesContainer;