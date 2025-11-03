"use client";
import { useEffect, useState } from "react";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useSearchParams } from "next/navigation";
import { Alert, AlertTitle, AlertDescription } from "@/components/ui/alert";
import { Terminal } from "lucide-react";

function CVUploader({ onUploadSuccess }: { onUploadSuccess: (data: any) => void }) {
  return <div>CVUploader component (à implémenter)</div>;
}

function ProfileForm({ cvData }: { cvData: any }) {
  return <div>ProfileForm component (à implémenter)</div>;
}

export default function ProfileSetupPage() {
  const [cvJson, setCvJson] = useState<any | null>(null);
  const [step, setStep] = useState(1);
  const [cvData, setCvData] = useState<any | null>(null);
  const searchParams = useSearchParams();
  const cvError = searchParams.get('error') === 'cv_required';

  useEffect(() => {
    if (typeof window !== "undefined") {
      const stored = localStorage.getItem("cv_json");
      if (stored) {
        try {
          setCvJson(JSON.parse(stored));
        } catch {
          setCvJson(null);
        }
      }
    }
  }, []);

  const handleUploadSuccess = (data: any) => {
    setCvData(data);
    setStep(2);
  };

  if (!cvJson) {
    return (
      <div className="w-full max-w-2xl mx-auto mt-12">
        <Card className="p-8 text-center">
          <h2 className="text-2xl font-bold mb-4">Aucun CV trouvé</h2>
          <p className="text-muted-foreground mb-4">Veuillez d'abord uploader votre CV pour voir votre profil ici.</p>
        </Card>
      </div>
    );
  }

  const { personal_info, summary, education, experience, skills, certifications, languages, projects } = cvJson;

  return (
    <div className="container mx-auto py-12">
      {cvError && (
        <Alert variant="destructive" className="mb-8 max-w-lg mx-auto">
          <Terminal className="h-4 w-4" />
          <AlertTitle>CV Required</AlertTitle>
          <AlertDescription>
            You must upload and save your profile before applying for a job.
          </AlertDescription>
        </Alert>
      )}

      {step === 1 && <CVUploader onUploadSuccess={handleUploadSuccess} />}
      {step === 2 && <ProfileForm cvData={cvData} />}

      <div className="w-full max-w-4xl mx-auto space-y-8 mt-8">
        <div className="text-center">
          <h2 className="text-3xl font-bold">Mon CV</h2>
          <p className="text-muted-foreground">Voici les informations extraites de votre CV.</p>
        </div>

        {/* Infos personnelles */}
        <Card className="p-6">
          <h3 className="text-xl font-semibold mb-4">Informations personnelles</h3>
          <div className="grid md:grid-cols-2 gap-4">
            <div><Label>Nom</Label><Input value={personal_info?.name || ''} disabled /></div>
            <div><Label>Email</Label><Input value={personal_info?.email || ''} disabled /></div>
            <div><Label>Téléphone</Label><Input value={personal_info?.phone || ''} disabled /></div>
            <div><Label>Adresse</Label><Input value={personal_info?.address || ''} disabled /></div>
            <div><Label>LinkedIn</Label><Input value={personal_info?.linkedin || ''} disabled /></div>
            <div><Label>GitHub</Label><Input value={personal_info?.github || ''} disabled /></div>
          </div>
        </Card>

        {/* Résumé */}
        {summary && (
          <Card className="p-6">
            <h3 className="text-xl font-semibold mb-4">Résumé</h3>
            <Textarea value={summary} disabled />
          </Card>
        )}

        {/* Expérience */}
        {experience && experience.length > 0 && (
          <Card className="p-6">
            <h3 className="text-xl font-semibold mb-4">Expérience</h3>
            <div className="space-y-4">
              {experience.map((exp: any, idx: number) => (
                <div key={idx} className="p-4 border rounded-lg">
                  <div className="font-semibold">{exp.title} - {exp.company}</div>
                  <div className="text-sm text-muted-foreground">{exp.location} | {exp.start_date} - {exp.end_date}</div>
                  <div className="mt-2">{exp.responsibilities}</div>
                </div>
              ))}
            </div>
          </Card>
        )}

        {/* Formation */}
        {education && education.length > 0 && (
          <Card className="p-6">
            <h3 className="text-xl font-semibold mb-4">Formation</h3>
            <div className="space-y-4">
              {education.map((edu: any, idx: number) => (
                <div key={idx} className="p-4 border rounded-lg">
                  <div className="font-semibold">{edu.degree} - {edu.school}</div>
                  <div className="text-sm text-muted-foreground">{edu.start_year} - {edu.end_year}</div>
                  <div className="mt-2">{edu.details}</div>
                </div>
              ))}
            </div>
          </Card>
        )}

        {/* Projets */}
        {projects && projects.length > 0 && (
          <Card className="p-6">
            <h3 className="text-xl font-semibold mb-4">Projets</h3>
            <div className="space-y-4">
              {projects.map((proj: any, idx: number) => (
                <div key={idx} className="p-4 border rounded-lg">
                  <div className="font-semibold">{proj.name}</div>
                  <div className="text-sm text-muted-foreground">{proj.technologies}</div>
                  <div className="mt-2">{proj.description}</div>
                </div>
              ))}
            </div>
          </Card>
        )}

        {/* Compétences */}
        {skills && skills.length > 0 && (
          <Card className="p-6">
            <h3 className="text-xl font-semibold mb-4">Compétences</h3>
            <div className="flex flex-wrap gap-2">
              {skills.map((skill: string, idx: number) => (
                <Badge key={idx} variant="secondary">{skill}</Badge>
              ))}
            </div>
          </Card>
        )}

        {/* Certifications */}
        {certifications && certifications.length > 0 && (
          <Card className="p-6">
            <h3 className="text-xl font-semibold mb-4">Certifications</h3>
            <div className="space-y-4">
              {certifications.map((cert: any, idx: number) => (
                <div key={idx} className="p-4 border rounded-lg">
                  <div className="font-semibold">{cert.name}</div>
                  <div className="text-sm text-muted-foreground">{cert.date}</div>
                </div>
              ))}
            </div>
          </Card>
        )}

        {/* Langues */}
        {languages && languages.length > 0 && (
          <Card className="p-6">
            <h3 className="text-xl font-semibold mb-4">Langues</h3>
            <div className="space-y-4">
              {languages.map((lang: any, idx: number) => (
                <div key={idx} className="p-4 border rounded-lg">
                  <div className="font-semibold">{lang.language}</div>
                  <div className="text-sm text-muted-foreground">{lang.level}</div>
                </div>
              ))}
            </div>
          </Card>
        )}
      </div>
    </div>
  );
}