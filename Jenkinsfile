pipeline {
    agent any

    stages{
        stage("Code"){
            steps {
                echo "Cloning the code"
                git url:"https://github.com/tejeschavan99d/tejes.chavan.git", branch: "feature/new"
            }
        }
        stage("build"){
            steps {
                echo "Building the image"
            }
        }
        stage("Push to Docker Hub"){
            steps {
                echo "Pushing image into docker"
            }
        }
        stage("Deploy"){
            steps {
                echo "Deploying container"
            }
        }
    }
}