#!/bin/bash
swapoff -a
modprobe br_netfilter
sysctl -w net.ipv4.ip_forward=1
