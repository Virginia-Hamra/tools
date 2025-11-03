from pptx import Presentation

# Re-create the presentation since the state was reset
prs = Presentation()

# Function to add a detailed slide with a title and content
def add_detailed_slide(title, content):
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    title_placeholder = slide.shapes.title
    content_placeholder = slide.placeholders[1]
    title_placeholder.text = title
    content_placeholder.text = content

# Slide 1: Title Slide
slide_layout = prs.slide_layouts[0]
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
subtitle = slide.placeholders[1]
title.text = "Session 1: Azure Overview + Q&A"
subtitle.text = "Deep Dive into Azure DevOps for DevSecOps Engineers"

# Slide 2: Objective
add_detailed_slide("Objective",
    "- Provide an in-depth understanding of Azure DevOps core services.\n"
    "- Explain how to apply DevSecOps principles for secure development.\n"
    "- Demonstrate best practices for project management, governance, and compliance.\n"
    "- Equip teams to enhance their security posture using Azure DevOps tools."
)

# Slide 3: Azure DevOps Core Services (DevSecOps Perspective)
add_detailed_slide("Azure DevOps Core Services (DevSecOps)",
    "**1. Azure Repos (Source Control):**\n"
    "- Use Git for version control and secure code management.\n"
    "- Apply branch policies for pull requests, mandatory code reviews, and approvals.\n"
    "- Enable repo scanning with tools like SonarCloud or GitHub Advanced Security.\n\n"
    "**2. Azure Pipelines (CI/CD Automation):**\n"
    "- Implement CI/CD pipelines for automated builds and releases.\n"
    "- Use Infrastructure as Code (IaC) with Terraform or Bicep.\n"
    "- Integrate security tools (SAST, DAST, container scanning).\n\n"
    "**3. Azure Boards (Project Management):**\n"
    "- Plan work with Agile boards, backlogs, and sprints.\n"
    "- Track progress and identify risks using dashboards and burndown charts.\n\n"
    "**4. Azure Test Plans:**\n"
    "- Centralize manual and exploratory testing.\n"
    "- Automate test runs within CI/CD pipelines.\n\n"
    "**5. Azure Artifacts:**\n"
    "- Securely store and share packages (NuGet, npm, Maven).\n"
    "- Apply retention policies and artifact versioning."
)

# Slide 4: Projects, Teams, Governance, and Policies
add_detailed_slide("Projects, Teams, Governance, and Policies",
    "**Projects:**\n"
    "- Create logical boundaries with separate repositories, pipelines, and artifacts.\n"
    "- Use project templates for consistent security settings.\n\n"
    "**Teams:**\n"
    "- Create cross-functional teams for DevSecOps collaboration.\n"
    "- Assign roles like developers, security analysts, and testers.\n\n"
    "**Governance:**\n"
    "- Centralize identity management with Azure Active Directory (AAD).\n"
    "- Enable RBAC (Role-Based Access Control) for resource security.\n"
    "- Use service connections for secure integrations (least privilege principle).\n\n"
    "**Policies:**\n"
    "- Require branch protection with code reviews and automated builds.\n"
    "- Enforce pipeline security checks before deployments.\n"
    "- Apply secrets management through Azure Key Vault."
)

# Slide 5: Best Practices for a Healthy Azure DevOps Organization
add_detailed_slide("Best Practices for a Healthy Azure DevOps Organization",
    "**1. Security & Compliance:**\n"
    "- Enable MFA (Multi-Factor Authentication).\n"
    "- Use Azure Policy to enforce security baselines.\n"
    "- Apply vulnerability management tools like Microsoft Defender.\n\n"
    "**2. CI/CD Best Practices:**\n"
    "- Shift security left: Run security checks early.\n"
    "- Apply approval gates and release validations.\n"
    "- Automate deployment rollbacks for failures.\n\n"
    "**3. Access Control:**\n"
    "- Follow the principle of least privilege.\n"
    "- Regularly review access permissions.\n"
    "- Audit project activity logs using Azure Monitor and Log Analytics.\n\n"
    "**4. Documentation & Monitoring:**\n"
    "- Maintain clear project documentation.\n"
    "- Use dashboards for release tracking and performance metrics.\n"
    "- Set up alerts for critical CI/CD pipeline failures."
)

# Slide 6: Q&A Session
add_detailed_slide("Questions & Answers",
    "**We’ve covered:**\n"
    "- Azure DevOps core services from a DevSecOps perspective.\n"
    "- Project management, governance, and security best practices.\n"
    "- CI/CD automation and secure development lifecycle principles.\n\n"
    "**Let’s address your questions and dive deeper into specific topics!**"
)

# Slide 7: Closing
add_detailed_slide("Thank You",
    "Thank you for attending Session 1!\n\n"
    "Looking forward to our next session on advanced Azure DevOps security integrations.\n"
    "For follow-up questions, contact [Your Name/Email]."
)

# Save the presentation with deeper DevSecOps content
output_file = "Azure_DevOps_DeepDive_DevSecOps_Fixed.pptx"
prs.save(output_file)

output_file
