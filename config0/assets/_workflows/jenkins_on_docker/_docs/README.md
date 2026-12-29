# Install Jenkins on an Ubuntu server

The `on_docker` execgroup uses the Ansible wrapper, which runs `install.yml`
on localhost, not over SSH to `hostname`. The playbook installs Docker and
starts Jenkins with Docker Compose. The workflow publishes the hostname,
public IP address, Jenkins URL and admin username on the run page.

The workflow reads `private_key` from the named `ssh_key_pair` or `ssh_public_key`
record. A record with only `private_key_ssm_path` cannot supply that field.

The playbook reads `/var/lib/jenkins/secrets/initialAdminPassword` on the host running Ansible. The URL on the run page uses `hostname`'s public IP, which may point to a different host.

## Variables

### Required
| Name | Description | Default |
|------|-------------|---------|
| hostname | Server hostname | &nbsp; |
| ssh_key_name | Name of the resource that holds the SSH private key | &nbsp; |

### Optional
| Name | Description | Default |
|------|-------------|---------|
| publish_private_key | Set to `true` to show the base64-encoded private key on the run page. Base64 is not encryption. | `false` |

## Dependencies

### Execgroups
- [config0-hub:::jenkins::on_docker](http://config0.http.redirects.s3-website-us-east-1.amazonaws.com/assets/exec/groups/config0-hub/jenkins/on_docker/default)

### Scripts
- `config0-hub:::ansible::resource_wrapper`

## License
<pre>
Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, version 3 of the License.
</pre>
