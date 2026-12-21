# Copilot code review for Azure Repos (summary)

Copilot code review for Azure Repos is generally available (GitHub Changelog, Nov 17, 2026).

1. An administrator turns on Copilot code review at the organization, project and repository level.
2. Add a branch policy on `main` to request a Copilot review automatically on pull requests (or request one manually from Reviewers).
3. Set the default effort (Lite or Balanced) for the project or repository; pick another level for a single review when needed.
4. Add custom instructions and agent skills so the review uses the HRS standard. Confirm in the Azure DevOps docs which file locations it reads.
5. Usage is billed in GitHub AI credits to the Azure subscription linked to the organization; set budget alerts in Azure Cost Management.

Start here: "Get started with Copilot code review for pull requests" in the Azure DevOps documentation.

Pipelines and branch policies for each autonomy level: `platforms/azure-devops/README.md`.
Build validation for the gates: `platforms/azure-devops/gates.yml`.
