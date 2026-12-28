"""
# Copyright (C) 2025 Gary Leong <gary@config0.com>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""

def _get_public_ip(workflow):

    _lookup = {"must_exists": True,
               "must_be_one": True,
               "resource_type": "server",
               "hostname": workflow.hostname}

    return list(workflow.get_resource(**_lookup))[0]["public_ip"]


def _get_private_key_hash(workflow):

    # No ssh_key_pair row is the expected miss that falls through to the
    # ssh_public_key row, which must exist.
    rows = workflow.get_resource(resource_type="ssh_key_pair",
                                 name=workflow.ssh_key_name)

    if not rows:
        rows = workflow.get_resource(must_exists=True,
                                     resource_type="ssh_public_key",
                                     name=workflow.ssh_key_name)

    private_key = rows[0]["private_key"]

    return workflow.serialize(private_key, json=False)


def run(workflowargs):

    import json

    # instantiate authoring workflow
    workflow = newWorkflow(workflowargs)

    # Add default variables
    workflow.parse.add_required(key="hostname")
    workflow.parse.add_required(key="ssh_key_name")
    workflow.parse.add_optional(key="publish_private_key",
                                default=False,
                                types="bool")

    # Add execgroup
    workflow.add_execgroup("config0-hub:::jenkins::on_docker")

    # Initialize
    workflow.init_variables()
    workflow.init_execgroups()

    public_ip = _get_public_ip(workflow)
    _private_key_hash = _get_private_key_hash(workflow)

    # generate stateful id
    stateful_id = workflow.random_id(size=10)

    env_vars = {
        "STATEFUL_ID": stateful_id,
        "ANSIBLE_DIR": "var/tmp/ansible",
        "ANS_VAR_private_key": _private_key_hash,  # expects base64 string
        "ANS_VAR_hosts": workflow.serialize(json.dumps({"all": [public_ip]}), json=False),
        "ANS_VAR_exec_ymls": "install.yml",
        "ANSIBLE_EXEC_YMLS": "install.yml"
    }

    human_description = "Install Jenkins for Ansible"
    inputargs = {
        "display": True,
        "human_description": human_description,
        "env_vars": json.dumps(env_vars.copy()),
        "stateful_id": stateful_id
    }

    workflow.on_docker.insert(**inputargs)

    # publish variables
    _publish_vars = {
        "hostname": workflow.hostname,
        "jenkins_ipaddress": public_ip,
        "jenkins_url": f"https://{public_ip}",
        "jenkins_user": "admin"
    }

    if workflow.publish_private_key:
        _publish_vars["private_key_b64"] = _private_key_hash

    workflow.output_to_ui(_publish_vars)

    return workflow.get_results()
