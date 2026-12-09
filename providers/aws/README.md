# AWS

**Status: guidance only. No machine-readable policies, and none planned in this format.** Most AWS APIs don't name the action in the path. EC2, IAM and STS send it as a query parameter (`?Action=TerminateInstances`), and many JSON APIs send it in an `X-Amz-Target` header to the path `/`. A policy file matches only the method and path, so it can't tell these actions apart. Use AWS's own controls, which are built for this.

## Controls to use instead

- **Give the agent an IAM role with temporary credentials, not long-term access keys**, and only the actions and resources it needs. Never give it root credentials. *(AWS recommendation)*
- **Add explicit `Deny` statements for actions the agent must never take**, such as `iam:*`, `organizations:*`, `kms:ScheduleKeyDeletion`, `s3:PutBucketPolicy` and `ec2:TerminateInstances` in production. An explicit deny wins over any allow. *(AWS IAM policy evaluation)*
- **Use a permissions boundary** so a role the agent creates can't have more access than the agent has. *(AWS recommendation)*
- **Use service control policies** to set the limit for a whole account, for example to keep agents out of production accounts. *(AWS recommendation)*
- **Turn on CloudTrail** in every region, to record each call the agent makes. *(AWS recommendation)*
- **Check access with IAM Access Analyzer** before you give the agent a role. *(AWS recommendation)*

## Actions to keep a person in the loop for

Delete and terminate actions, anything that makes data public (bucket policies, ACLs, snapshot sharing), security group changes, IAM changes, key policy changes, and actions that run up cost, such as launching large instances.

## Official sources

- [Security best practices in IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
- [Temporary security credentials in IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_temp.html)
- [IAM Access Analyzer](https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html)
- [AWS CloudTrail User Guide](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html)
- [AWS Security Reference Architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/welcome.html)

Reviewed 2026-12-09.
