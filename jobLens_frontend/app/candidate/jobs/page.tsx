"use client"

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog';
import { Badge } from "@/components/ui/badge";

// Helper to truncate text
const truncateWords = (text: string, numWords: number): string => {
  if (!text) return '';
  const words = text.split(' ');
  if (words.length <= numWords) {
    return text;
  }
  return words.slice(0, numWords).join(' ') + '...';
};

export default function JobsPage() {
  const router = useRouter();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [coverLetter, setCoverLetter] = useState('');
  const [isApplying, setIsApplying] = useState<string | null>(null); // Store job ID while applying

  useEffect(() => {
    const fetchJobs = async () => {
      setLoading(true);
      try {
        const response = await fetch('http://localhost:8000/jobs/');
        if (!response.ok) {
          throw new Error('Failed to fetch job offers.');
        }
        const data = await response.json();
        setJobs(data);
      } catch (err) {
        setError((err as Error).message);
      } finally {
        setLoading(false);
      }
    };
    fetchJobs();
  }, []);

  const handleApply = async (jobId: string) => {
    setIsApplying(jobId);
    setError('');
    try {
      if (typeof window === 'undefined') {
        throw new Error('localStorage is not available.');
      }
      const userStr = localStorage.getItem('user');
      const cvJsonStr = localStorage.getItem('cv_json');

      if (!userStr || !cvJsonStr) {
        router.push('/candidate/profile-setup?error=cv_required');
        return;
      }
      const user: User = JSON.parse(userStr);
      const cvJson = JSON.parse(cvJsonStr);

      const job = jobs.find(j => j._id === jobId);
      if (!job) {
        throw new Error('Job not found.');
      }
      if (!user._id || !user.full_name) {
        throw new Error('User information is incomplete.');
      }
      const jobApplication = {
        candidate_id: user._id,
        full_name: user.full_name,
        cv_json: cvJson,
        job_offer: job,
      };
      const response = await fetch(`http://localhost:8000/job-applications`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(jobApplication),
      });
      if (!response.ok) {
        let errMsg = 'Failed to apply for the job.';
        try {
          const err = await response.json();
          errMsg = err.detail || errMsg;
        } catch {}
        throw new Error(errMsg);
      }
      const result = await response.json();
      router.push(`/candidate/generate-cover-letter?id=${result._id}`);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setIsApplying(null);
    }
  };

  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-6">Job Opportunities</h1>
      {loading ? <p>Loading job offers...</p> : 
       error ? <p className="text-destructive">Error: {error}</p> : 
      (<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {jobs.length > 0 ? jobs.map((job) => (
          <Card key={job._id} className="flex flex-col">
            <CardHeader>
              <CardTitle>{job.title || 'No title'}</CardTitle>
              <p className="text-sm text-muted-foreground">{job.company_name || 'N/A'}</p>
              <p className="text-sm text-muted-foreground pt-1">{job.location || 'N/A'}</p>
            </CardHeader>
            <CardContent className="grow">
              <p className="text-sm mb-4">{truncateWords(job.description || '', 50)}</p>
              <div className="flex flex-wrap gap-2 text-xs">
                {job.experienceLevel && <Badge variant="secondary">{job.experienceLevel}</Badge>}
                {job.workType && <Badge variant="secondary">{job.workType}</Badge>}
                {job.salary && <Badge variant="outline">{job.salary}</Badge>}
              </div>
            </CardContent>
            <CardFooter className="flex justify-between mt-auto">
               <Dialog>
                <DialogTrigger asChild>
                  <Button variant="outline">View Details</Button>
                </DialogTrigger>
                <DialogContent className="max-w-3xl">
                  <DialogHeader><DialogTitle>{job.title || 'No title'}</DialogTitle></DialogHeader>
                  <div className="prose max-h-[70vh] overflow-y-auto p-4">
                    <p><strong>Location:</strong> {job.location || 'N/A'}</p>
                    <div dangerouslySetInnerHTML={{ __html: job.description || '' }} />
                  </div>
                </DialogContent>
              </Dialog>
              <Button onClick={() => handleApply(job._id)} disabled={isApplying === job._id}>
                {isApplying === job._id ? 'Applying...' : 'Apply'}
              </Button>
            </CardFooter>
          </Card>
        )) : <p>No job offers found.</p>}
      </div>)}

      <Dialog open={!!coverLetter} onOpenChange={() => setCoverLetter('')}>
        <DialogContent className="max-w-3xl">
          <DialogHeader><DialogTitle>Your Generated Cover Letter</DialogTitle></DialogHeader>
          <div className="prose max-h-[70vh] overflow-y-auto whitespace-pre-wrap p-4">
            {coverLetter}
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}

// Types
interface Job {
  _id: string;
  title: string;
  company_name?: string;
  location?: string;
  description?: string;
  experienceLevel?: string;
  workType?: string;
  salary?: string;
}

interface User {
  _id: string;
  full_name: string;
}