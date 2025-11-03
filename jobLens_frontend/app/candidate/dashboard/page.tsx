"use client"

import { useState } from "react"
import CandidateSidebar from "@/components/candidate-sidebar"

export default function CandidateDashboard() {
  const [isSidebarOpen, setIsSidebarOpen] = useState(false)

  return (
    <div className="flex min-h-screen">
      <CandidateSidebar
        activeTab="dashboard" // Default to dashboard
        setActiveTab={() => {}} // No longer needed for tabs
        isOpen={isSidebarOpen}
        setIsOpen={setIsSidebarOpen}
      />
      <main className="flex-1 p-8">
        <h1 className="text-3xl font-bold">Welcome to your Dashboard</h1>
        <p className="text-muted-foreground mt-2">Select an option from the sidebar to get started.</p>
      </main>
    </div>
  )
}
