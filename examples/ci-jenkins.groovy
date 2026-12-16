pipeline {
  agent any
  stages {
    stage('OpenAPILint') {
      steps { sh 'pip install -e . pytest && pytest -q' }
    }
  }
}
