"use client"

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation' // Import useRouter
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from '@/components/ui/card'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog'
import { Badge } from "@/components/ui/badge"

import { Input } from '@/components/ui/input';

// Helper to truncate text
const truncateWords = (text, numWords) => {
  if (!text) return '';
  const words = text.split(' ');
  if (words.length <= numWords) {
    return text;
  }
  return words.slice(0, numWords).join(' ') + '...';
};

export default function JobPostings() {
  const router = useRouter();
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [filters, setFilters] = useState({ search: '', location: '' });

  useEffect(() => {
    const fetchJobs = async () => {
      setLoading(true);
      try {
        const response = await fetch(`http://localhost:8000/jobs/`);
        if (!response.ok) {
          throw new Error('Failed to fetch job offers.');
        }
        const data = await response.json();
        setJobs(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    
    fetchJobs();
  }, []); // Dependency array is now empty, so it only runs once on mount

  // ... (handleApply function is the same)

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold">Job Opportunities</h1>
      
      {loading ? <p>Loading job offers...</p> : 
       error ? <p className="text-destructive">Error: {error}</p> : 
      (<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {jobs.length > 0 ? jobs.map((job) => (
          <Card key={job._id} className="flex flex-col">
            {/* ... (Card content as before) ... */}
          </Card>
        )) : <p>No job offers found.</p>}
      </div>)}

      {/* ... (Dialogs for details and cover letter are the same) ... */}
    </div>
  );
}