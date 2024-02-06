# dbk-dataplatform-eds-pci-data-pipelines
Data pipeline implementation for processing PCI data for EDS

**Steps to follow for feature development and prod release - **


1. Start by creating a feature branch named "feature/{keyword-for-feature}" from the "dev" branch and carry out your development work.
2. Test the changes made in the feature branch within a dev pci environment.
3. To merge the feature changes into the "dev" branch, submit a Pull Request (PR). Approval from the NCR team is required for this PR. Once approved, the changes will be deployed to the dev pci environment.
4. Conduct integration testing in the development environment.
5. Initiate a PR to merge the changes from "dev" to the "qal" branch. Just like before, approval from the NCR team is required for this PR. Upon approval, the changes will be deployed to the pci QA environment.
6. Conduct integration testing in the pci QA environment.
7. Create a tag from the QAL branch and then create a release from the newly generated tag.Ensure you provide a descriptive title and release notes. You can use the "generate release notes" feature for automatic description generation. Don't forget to select "Set as the latest release." Note that the release pipeline will always deploy using the latest release.
8. After the tag is created, click on action and select "PCI Release pipeline".Click on the workflow Dispatch button and in the branch section select the latest tag created.Select the environment stg or prd and click on the workflow

These steps outline the process of developing, testing, and deploying changes in your development workflow.

