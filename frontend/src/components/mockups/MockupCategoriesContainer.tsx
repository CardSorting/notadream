'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { apiService } from '@/lib/api';
import { useAuth } from '@/contexts/AuthContext';
import MockupCategoriesView from './MockupCategoriesView';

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

const MockupCategoriesContainer: React.FC = () => {
  const { user, profile, isLoading: authLoading } = useAuth();
  const router = useRouter();
  const [templates, setTemplates] = useState<MockupTemplate[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<MockupTemplate[]>([]);
  const [showSearchResults, setShowSearchResults] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  // Load all templates to get category counts
  useEffect(() => {
    const loadTemplates = async () => {
      try {
        setIsLoading(true);
        const response = await apiService.getMockupTemplates();
        const allTemplates = Array.isArray(response.data) 
          ? response.data 
          : (response.data as any).results || [];
        setTemplates(allTemplates);
      } catch (err) {
        console.error('Failed to load templates:', err);
      } finally {
        setIsLoading(false);
      }
    };
    
    loadTemplates();
  }, []);

  // Search functionality
  useEffect(() => {
    if (searchQuery.trim()) {
      const results = templates.filter(template =>
        template.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        template.template_type.toLowerCase().includes(searchQuery.toLowerCase()) ||
        template.category.toLowerCase().includes(searchQuery.toLowerCase())
      );
      setSearchResults(results);
      setShowSearchResults(true);
    } else {
      setSearchResults([]);
      setShowSearchResults(false);
    }
  }, [searchQuery, templates]);

  const handleTemplateClick = (template: MockupTemplate) => {
    router.push(`/mockups/${template.category}?highlight=${template.id}`);
  };

  const handleCategoryClick = (category: 'apparel' | 'accessories') => {
    router.push(`/mockups/${category}`);
  };

  const handleSearchInputChange = (value: string) => {
    setSearchQuery(value);
  };

  const apparelCount = templates.filter(t => t.category === 'apparel').length;
  const accessoriesCount = templates.filter(t => t.category === 'accessories').length;

  // Show loading state while auth is being determined
  if (authLoading) {
    return (
      <MockupCategoriesView
        isAuthenticated={true}
        isLoading={true}
        templates={[]}
        searchQuery=""
        searchResults={[]}
        showSearchResults={false}
        apparelCount={0}
        accessoriesCount={0}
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
        templates={[]}
        searchQuery=""
        searchResults={[]}
        showSearchResults={false}
        apparelCount={0}
        accessoriesCount={0}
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
      templates={templates}
      searchQuery={searchQuery}
      searchResults={searchResults}
      showSearchResults={showSearchResults}
      apparelCount={apparelCount}
      accessoriesCount={accessoriesCount}
      userBalance={profile?.credit_balance || 0}
      onSearchInputChange={handleSearchInputChange}
      onTemplateClick={handleTemplateClick}
      onCategoryClick={handleCategoryClick}
    />
  );
};

export default MockupCategoriesContainer;