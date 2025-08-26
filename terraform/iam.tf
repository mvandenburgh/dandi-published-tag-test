# Provision credentials for `dandi-api-heroku` IAM user

data "aws_iam_user" "dandi_api_heroku" {
  user_name = "dandi-api-heroku"
}

resource "aws_iam_access_key" "dandi_api_heroku" {
  user = data.aws_iam_user.dandi_api_heroku.user_name
}
