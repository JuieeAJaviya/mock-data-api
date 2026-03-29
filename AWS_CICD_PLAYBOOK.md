# AWS CI/CD DevOps Pipeline Playbook

This playbook provides a detailed, step-by-step guide to executing the AWS side of the CI/CD pipeline for the Mock Data Generator microservice.

## Step 1: Pushing this repo to GitHub
1. Initialize a new git repository in your project directory: `git init`
2. Add all files: `git add .`
3. Commit the changes: `git commit -m "Initial commit of Mock Data Generator and CI/CD config"`
4. Create a new repository on GitHub (e.g., `myapp-repo`).
5. Link your local repo to GitHub: `git remote add origin https://github.com/YOUR_USERNAME/myapp-repo.git`
6. Push to the main branch: `git push -u origin main`

## Step 2: Creating the ECR Repository
1. Log into the AWS Management Console and navigate to **Elastic Container Registry (ECR)**.
2. Click **Create repository**.
3. Set the repository name to `myapp-repo`.
4. Keep the visibility settings as Private (or Public depending on your needs).
5. Click **Create repository**.

## Step 3: Setting up the ECS Fargate Cluster
1. Navigate to **Elastic Container Service (ECS)**.
2. Click **Clusters** and then **Create Cluster**. Name it `myapp-cluster`, select AWS Fargate (serverless), and create it.
3. Once the cluster is created, go to **Task Definitions** and click **Create new task definition**.
   - Select AWS Fargate.
   - Name the task definition `myapp-task`.
   - Under Container Details, set the Container name to **exactly** `myapp-container` (this matches the `buildspec.yml` imagedefinitions.json output).
   - Set the Image URI to the one from your ECR repository (you can use the `:latest` tag for the placeholder).
   - Add port mapping for Container Port `8000`.
   - Click Create.
4. Go back to your Cluster and create a **Service**:
   - Compute Options: Capacity provider strategy (Fargate).
   - Application type: Service.
   - Task Definition: Select `myapp-task`.
   - Service name: `myapp-service`.
   - Networking: Ensure the proper VPC and Subnets are selected.
   - Load Balancing: Create a new Application Load Balancer (ALB), forward port 8000 to the container.
   - Click **Create**.

## Step 4: Setting up CodeBuild
1. Navigate to **CodeBuild** and click **Create build project**.
2. Name the project `myapp-build`.
3. **Source**: Select GitHub, authorize AWS to access your GitHub, and choose the repository you created in Step 1.
4. **Environment**:
   - Environment image: Managed image.
   - Operating system: Amazon Linux 2 (or Ubuntu).
   - Runtime: Standard.
   - Image: selects the latest standard image.
   - Privilege: Check the box "Enable this flag if you want to build Docker images" (Requires elevated privileges).
   - Edit the Service Role or create a new one. (Remember the role name for Step 6).
5. **Buildspec**: Choose "Use a buildspec file" (it will automatically find `buildspec.yml` in the root).
6. **Environment Variables**: Add the following Plaintext variables:
   - `AWS_ACCOUNT_ID`: Your 12-digit AWS Account ID.
   - `AWS_REGION`: Your AWS region (e.g., `us-east-1`).
   - `IMAGE_REPO_NAME`: `myapp-repo`
7. Click **Create build project**.

## Step 5: Setting up CodePipeline
1. Navigate to **CodePipeline** and click **Create pipeline**.
2. Name the pipeline `myapp-pipeline`. Allow it to create a new service role.
3. **Source Stage**: 
   - Source Provider: GitHub (Version 2).
   - Connect to GitHub and select your repository and branch (`main`).
4. **Build Stage**:
   - Build Provider: AWS CodeBuild.
   - Project name: Select the `myapp-build` project created in Step 4.
5. **Deploy Stage**:
   - Deploy Provider: Amazon ECS.
   - Cluster name: `myapp-cluster`.
   - Service name: `myapp-service`.
   - Image definitions file: Enter `imagedefinitions.json`.
6. Click **Create pipeline**.

## Step 6: IAM Policies for CodeBuild Role
To successfully push to ECR and deploy, the CodeBuild Service Role must have the correct permissions.
1. Go to **IAM** -> **Roles** and find the role created for CodeBuild (from Step 4).
2. Attach the `AmazonEC2ContainerRegistryPowerUser` policy to allow ECR push/pull.
3. Alternatively, create an inline policy with the following specific permissions:
```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "ecr:GetAuthorizationToken",
                "ecr:BatchCheckLayerAvailability",
                "ecr:GetDownloadUrlForLayer",
                "ecr:GetRepositoryPolicy",
                "ecr:DescribeRepositories",
                "ecr:ListImages",
                "ecr:DescribeImages",
                "ecr:BatchGetImage",
                "ecr:InitiateLayerUpload",
                "ecr:UploadLayerPart",
                "ecr:CompleteLayerUpload",
                "ecr:PutImage"
            ],
            "Resource": "*"
        }
    ]
}
```
*(Ensure CodePipeline role also has ECS deployment permissions, which are usually handled by the pipeline creation wizard).*
