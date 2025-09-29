resource "aws_s3_bucket" "this" {
  bucket = "dandi-published-test"
}

resource "aws_s3_bucket_versioning" "this" {
  bucket = aws_s3_bucket.this.id

  versioning_configuration {
    status = "Enabled"
  }
}

# TODO: doesn't apply
data "aws_iam_policy_document" "this" {
  statement {
    sid    = "PreventDeletionOfPublishedObjects"
    effect = "Deny"
    principals {
      type        = "*"
      identifiers = ["*"]
    }
    actions = [
      "s3:DeleteObject",
    ]
    resources = ["${aws_s3_bucket.this.arn}/*"]
    condition {
      test     = "StringEquals"
      variable = "s3:ExistingObjectTag/published"
      values   = ["true"]
    }
  }
}

resource "aws_s3_bucket_policy" "this" {
  bucket = aws_s3_bucket.this.id
  policy = data.aws_iam_policy_document.this.json

  depends_on = [
    # ACLs must be disabled before applying the bucket policy
    aws_s3_bucket_ownership_controls.this
  ]
}


# Other bucket configurations copy pasted from dandi-infrastructure
resource "aws_s3_bucket_server_side_encryption_configuration" "this" {
  bucket = aws_s3_bucket.this.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_cors_configuration" "this" {
  bucket = aws_s3_bucket.this.id

  cors_rule {
    allowed_origins = [
      "*",
    ]
    allowed_methods = [
      "PUT",
      "POST",
      "GET",
      "HEAD",
      "DELETE",
    ]
    allowed_headers = [
      "*"
    ]
    expose_headers = [
      "ETag",
    ]
    max_age_seconds = 3000
  }
}

# From `terraform-heroku-resonant//modules/storage`
# https://github.com/kitware-resonant/terraform-heroku-resonant/blob/master/modules/storage/main.tf#L85
resource "aws_s3_bucket_ownership_controls" "this" {
  bucket = aws_s3_bucket.this.id
  rule {
    # Disable all ACLs, as they are discouraged for typical use cases
    # https://docs.aws.amazon.com/AmazonS3/latest/userguide/about-object-ownership.html
    object_ownership = "BucketOwnerEnforced"
  }
}
