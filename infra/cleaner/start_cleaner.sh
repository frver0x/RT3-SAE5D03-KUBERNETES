#!/bin/bash
export OS_CLOUD="openstack" 
export project_id='6324e063072b435b89358edb707ebc9d'
go run main.go --project $project_id --dry-run=false

