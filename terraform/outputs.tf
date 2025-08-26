output "dandi_api_heroku_access_key_id" {
  value = aws_iam_access_key.dandi_api_heroku.id
}

output "dandi_api_heroku_secret_access_key" {
  value     = aws_iam_access_key.dandi_api_heroku.secret
  sensitive = true
}
