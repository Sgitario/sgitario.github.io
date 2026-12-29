---
layout: post
title: AWS Certified Solutions Architect Summary
date: 2019-06-25
tags: [ AWS ]
---

I'm preparing for the [AWS Certified Solutions Architect exam](https://aws.amazon.com/es/certification/certified-solutions-architect-associate/) by taking [Ryan Kroonenburg's Udemy course](https://www.udemy.com/aws-certified-solutions-architect-associate).

AWS is one of the most popular cloud platforms. Since I've been using it for several years, I decided to prepare for this exam to deepen my specialization.

# The exam composition

- 130 minutes.
- 60 scenario-based questions.
- Multiple choice
- Scores range from 100 to 1,000; the passing score is 720.
- The qualification is valid for two years.

# AWS: 10,000-Foot Overview

![AWS Stack]({{ site.url }}{{ site.baseurl }}/images/aws_stack.png)

The exam focuses on:

- AWS Global Infrastructure
- Security, Identity & Compliance
- Compute: EC2, Lambda
- Storage: S3
- Databases: RDS, DynamoDB
- Network & Content Delivery: CloudFront, Route 53, VPC

## The Basics: Regions, Availability Zones, Edge Locations

> Number of edge locations > Number of Availability Zones > Number of regions

**A region** is a geographic area where AWS hosts resources. Each region contains multiple **Availability Zones**.

**An Availability Zone** consists of one or more data centers within a region. The zones are physically separated and isolated from failures such as power or network outages.

**An edge location** is a site where end users access AWS services. CloudFront uses edge locations to cache content for faster delivery. Edge locations also serve **CloudFront** and **Route 53** requests, which are automatically routed to the nearest location.

# IAM: Identity Access Management

IAM manages users and their access to the AWS Console. The basics:

- Use fine-grained permissions to control access.
- Identity federation (including Active Directory, Facebook, LinkedIn, and other providers).
- The "root account" is created when you first set up your AWS account. It has full administrator access.
- Enable multi-factor authentication for the root account.
- Configure password policies.
- IAM is global and is not scoped to individual regions.
- New users have no permissions by default. Grant access through the console, programmatically, or both. Programmatic access requires an Access Key ID and Secret Access Key.

**Users** can be organized into **Groups**.
A **Policy** is a JSON document that defines permissions. Policies can be attached to **Roles**, which we can create as needed.
We can attach policies or roles to **Users** or **Groups**.

## How to create a Role

1. Go to **IAM > Roles > Create Role**.
2. Choose the service that will use the role.
3. Attach policies.

- Roles are more secure than storing your access key and secret access key on individual EC2 instances.
- Roles are easier to manage.
- Roles can be assigned to an EC2 instance after it is created using both the console and command line.
- Roles are universal - you can use them in any region.

## Create a billing alarm

1. Go to **My Account > Billing Dashboard > Billing Preferences**.
2. Enable **Receive Billing Alerts**.
3. Go to **Services > CloudWatch > Billing**.
4. Configure the billing alarm threshold.

# AWS Command Line

```bash
> sudo su
> aws configue
AWS Access Key ID: xxx
AWS Secret Access Key: YYY
Default region name: zzz
Default output format: 
> aws s3 ls -> see the list of buckets in S3
> aws s3 mb s3://testbucket -> make bucket
```

# S3

S3 provides secure, durable, highly scalable object storage. The basics:

- S3 is object-based. An object consists of a key (its name), a value (the file contents in bytes), a version ID, metadata, and other subresources such as access control lists.
- Objects can range in size from 0 bytes to 5 TB.
- Storage capacity is unlimited.
- Objects are organized into buckets, which are similar to folders. Bucket names must be globally unique.
- New objects are immediately available, but updates (PUTs and DELETEs) may be eventually consistent.
- 99.9(...)% availability and 99.9999999999 durability.
- Tiered storage: Store objects in different classes with different availability and cost profiles.
- Lifecycle management: Move objects between storage classes based on activity or age, and configure expiration.
- Versioning: Keep multiple versions of an object. Once enabled, versioning can only be suspended, not disabled.
- Encryption: Use SSL/TLS for transport and SSE-S3 for server-side encryption.
- Multi-factor authentication for deleting objects.
- Secure data with access control lists or bucket policies.

## Storage Classes
- S3 Standard
- S3 IA: For infrequently accessed data that still requires rapid access. Storage costs less than S3 Standard, but retrieval fees apply.
- S3 One Zone-IA: For infrequently accessed data that does not require multiple Availability Zones. This is the lowest-cost option.
- S3 Intelligent-Tiering: Uses machine learning to move objects to the most cost-effective storage class.
- S3 Glacier: For data archiving. Secure, durable, low-cost storage. Retrieval times configurable from minutes to hours. 
- S3 Glacier Deep Archive: Similar to Glacier, with retrieval times of up to 12 hours.

![AWS Storage Classes]({{ site.url }}{{ site.baseurl }}/images/aws-s3-storage-classes.png)

## Transfer Acceleration

Amazon S3 Transfer Acceleration enables fast, easy, and secure transfer of files over long distances between your end users and an S3 bucket. It takes advantage of Amazon CloudFront's globally distributed edge locations: as the data arrives at an edge location, data is routed to Amazon S3 over an optimized network path.

## Security

We can configure S3 to log access to objects. Secure your data with **access control lists** or **bucket policies**.

Encryption options include:
- **In transit:** SSL/TLS.
- **At rest (server-side):** S3-managed keys (SSE-S3), AWS Key Management Service (SSE-KMS), or customer-provided keys (SSE-C).
- **Client-side encryption.**

## Cross Region Replication

To replicate data across regions:

1. Create a bucket.
2. Go to **Management > Replication**.
3. Enable versioning on both the source and destination buckets.
4. Set the source and destination.
5. Select or create the required role.

Objects already in a bucket, as well as delete markers and previous versions, are not replicated automatically. Replication applies only to new objects.

## Pricing
- By Storage class
- By Requests
- By Storage Management Pricing
- By Data Transfer Pricing
- By Transfer Acceleration
- By Cross Region Replication Pricing

# CloudFront

A content delivery network (CDN) is a system of distributed servers that delivers webpages and other content based on the user's location and the content's origin.
- **Edge location:** Caches content for a configured time to live (TTL). We can invalidate cached objects, but a fee may apply.
- **Origin:** The source of the files distributed by the CDN. This can be an S3 bucket, an EC2 instance, an Elastic Load Balancer, or Route 53.
- **Distribution:** The CDN configuration that uses a collection of edge locations.
- **Types:** **Web distribution** routes websites; **RTMP** is used for media streaming.

# Storage Gateway

Storage Gateway connects an on-premises software appliance to cloud storage, providing secure integration between an organization's IT environment and AWS storage. It lets you store data in the AWS cloud for scalable, cost-effective storage.

| Type  | Description | 
| ------------- | ------------- | 
| File Gateway (NFS) | Files are stored as objects in S3 buckets and accessed through an NFS mount point. |
| Volume Gateway (iSCSI) | Provides block storage through iSCSI. Files are stored in the cloud as Amazon EBS snapshots. There are two types: stored volumes and cached volumes. |
| Tape Gateway (VTL) | Provides a durable, cost-effective way to archive data in the AWS Cloud, using a mechanism similar to Volume Gateway. |

# EC2: Elastic Compute Cloud

EC2 provides resizable compute capacity in the cloud. It reduces the time needed to provision and start new server instances to minutes, allowing you to scale capacity up or down as your requirements change.

- **Termination protection:** Disabled by default. Enable it to prevent an EC2 instance from being terminated accidentally.
- By default, an EC2 instance is linked to an EBS volume that is deleted when the instance is terminated. This default volume cannot be encrypted, but we can add encrypted volumes.
- **Security groups:** Inbound traffic is blocked by default, while outbound traffic is allowed. Changes take effect immediately, and groups can be shared by EC2 instances. Security groups support allow rules only; use Network ACLs to block IP addresses.
- Metadata: useful to get information about an instance (curl http://ec-ip/latest/meta-data). Also to get user data (curl http://ec-ip/latest/user-data). 
- We can enable an Auto Scaling group to define the number of instances and subnets used when scaling.

## Pricing

| Type  | Description | Use Cases |
| ------------- | ------------- | ------------- |
| On Demand | Fixed rate by the hour (or by the second) | Low cost and flexibility. (1) Applications with short term, spiky or unpredictable workloads that cannot be interrupted. (2) Applications being developed or tested for the first time. |
| Reserved: Standard, Convertible, or Scheduled | Provides a capacity reservation and a significant discount on the hourly instance charge. Terms are one or three years. | (1) Applications with steady or predictable usage. (2) Applications that require reserved capacity. (3) Users able to make upfront payments to reduce total computing costs. |
| Spot | Enables you to bid whatever price you want for instance capacity, providing for even greater savings if your applications have flexible start and end times. | (1) Applications that have flexible start and end times. (2) Applications that are only feasible at very low compute prices. (3) Users with urgent computing needs for large amounts of additional capacity. |
| Dedicated hosts | A physical EC2 server dedicated to one customer. It can reduce costs by letting you use existing server-bound software licenses. Purchase it On-Demand (hourly) or reserve it for up to 70% off the On-Demand price. | (1) Useful for regulatory requirements that do not support multi-tenant virtualization. (2) Suitable for licenses that do not support multi-tenancy or cloud deployments. |

## Instance Types

![AWS EC2 Instance Types]({{ site.url }}{{ site.baseurl }}/images/aws-ec2-instance-types.png)

This won't be part of the exam. Here's a summary:
- F: For FPGA
- I: For IOPS
- G: Graphics
- H: High Disk Throughput
- T: Cheap general purpose
- D: For Density
- R: For RAM
- M: Main choice for general purpose apps
- C: For Compute
- P: Graphics (think Pics)
- X: Extreme Memory
- Z: Extreme Memory and CPU
- A: ARM-Based workloads
- U: Bare Metal

## Placement Groups

Placement group names must be unique within your AWS account. Only certain instance types can be launched in a placement group: compute-optimized, GPU, memory-optimized, and storage-optimized. We cannot move existing instances into a placement group; we must select the group when creating them.

- **Cluster placement group:** Groups instances within a single Availability Zone. Recommended for applications that need low network latency, high network throughput, or both. Only certain instance types can be launched in this mode.

- **Spread placement group:** Places instances on distinct underlying hardware. Recommended for applications with a small number of critical instances that should be kept separate.

# ELB: Load Balancing

There are three types: Application Load Balancers operate at the request level; Network Load Balancers provide very high performance at the connection level (Layer 4); and Classic Load Balancers support both. It's important to configure health checks properly.

If an EC2 instance does not respond within the idle timeout, the load balancer returns a 504 Gateway Timeout.

- To get the end user's IPv4 address, check the `X-Forwarded-For` header.
- ELB reports monitored instances as `InService` or `OutOfService`.
- Health checks determine instance health by sending requests to the instance.
- Load balancers have their own DNS name; they are not assigned a fixed IP address.

More concepts:
- Sticky sessions
- Cross Zone Load Balancing
- Path Patterns

# EBS: Elastic Block Store

EBS provides persistent block storage volumes for EC2 instances. An EBS volume is like a virtual hard disk in the cloud. Each volume is automatically replicated within its Availability Zone to protect against component failure and provide high availability and durability.

- We can create point-in-time snapshots of volumes in S3. Snapshots are incremental, so only blocks changed since the previous snapshot are copied. To snapshot an EBS volume serving as a root device, stop the instance first. We can create AMIs from volumes and snapshots.
- Snapshots of encrypted volumes are encrypted automatically, as are volumes restored from them. Only unencrypted snapshots can be shared with other AWS accounts or made public.
- We can change an EBS volume's size or storage type on the fly.
- EBS volumes must be in the same Availability Zone as their EC2 instance.
- Storage Types:

| Type | Description | Use Cases | API Name | Volume Size | Max. IOPS / Volume |
| ------------- | ------------- | ------------- | ------------- | ------------- |
| General Purpose (SSD) | General purpose that balances price and performance | Most work loads | gp2 | 1GB-16TB | 16000 |
| Provisioned IOPS (SSD) | Highest-performance SSD for mission-critical applications | Databases | io1 | 4GB-16TB | 64000 |
| Throughput Optimised Hard Disk Drive | Low cost HDD for freq. accessed, throughput-intensive workloads | Big Data & Data warehouses | st1 | 500GB-16TB | 500 |
| Cold HDD | Lowest cost HDD for less freq. accessed workloads | File Servers | sc1 | 500GB - 16TB | 250 |
| EBS Magnetic | Previous generation HDD | Workloads where data is infreq. accessed | Standard | 1GB-1TB | 40-200 |

## EBS-Backed Versus Instance Store

**An instance store** provides temporary block-level storage for an instance. Instance store volumes are sometimes called ephemeral storage. They use disks physically attached to the host computer and are ideal for temporary data that changes frequently, such as buffers, caches, and scratch data, or for data replicated across a fleet of instances.

- Instance store volumes cannot be stopped. If the underlying host fails, you will lose your data.

**An "EBS-backed" instance** is an EC2 instance that uses an EBS volume as its root device. EBS volumes are redundant virtual drives that are not tied to particular hardware, although they are restricted to one Availability Zone. This means an EBS volume can move between hardware within the same zone. You can think of EBS volumes as a kind of network-attached storage.

If the virtual machine's hardware fails, the EBS volume can be moved to another virtual machine and relaunched. In theory, you won't lose any data.

Another benefit is that EBS volumes can be backed up and duplicated easily. We can create snapshots, create new volumes, and launch EC2 instances from those duplicates.
- EBS-backed instances can be stopped without losing their data.
- By default, root volumes are deleted when an instance is terminated. We can configure AWS to keep an EBS volume instead.

# EFS: Elastic File System

Elastic File System is a file storage service for EC2 instances. EFS provides a simple interface for creating and configuring file systems. Its capacity grows and shrinks automatically as you add and remove files, so applications have storage when they need it.

After creating an EC2 instance, we need to mount the EFS file system:
- Use a TLS mount for encryption:

```bash
mount -t efs -o tls fs-xxxx:/ /target
```

- It also supports Network File System version 4 (NFSv4).
- We pay only for the storage we use; no pre-provisioning is required.
- It can scale to petabytes.
- It can support thousands of concurrent NFS connections.
- Data is stored across multiple AZs in a region.
- It provides read-after-write consistency (not eventual consistency).

# CloudWatch: Monitoring

CloudWatch monitors AWS resources and the applications running on AWS. Metrics include CPU, network, disk, and status checks.

- CloudWatch helps monitor performance.
- By default, CloudWatch monitors EC2 metrics every five minutes.
- Enable detailed monitoring to get one-minute intervals.
- We can create CloudWatch alarms that trigger notifications.
- **Dashboards:** Create dashboards to view what's happening in your AWS environment.
- **Alarms:** Notify you when specific thresholds are reached.
- **Events:** Help you respond to state changes in AWS resources.
- **Logs:** Aggregate log data.

# CloudTrail: Auditing

AWS CloudTrail increases visibility into user and resource activity by recording AWS Management Console actions and API calls. You can identify which users and accounts made calls, the source IP address, and when the calls occurred.

# RDS: Relational Database Service

RDS supports the following database engines: SQL Server, Oracle, MySQL, PostgreSQL, Aurora, and MariaDB. Its main features include:
- **Multi-AZ deployments** for disaster recovery. They are supported for MySQL, Oracle, SQL Server, PostgreSQL, and MariaDB.
- **Read replicas** for performance: We can distribute read traffic across replicas. They are supported for MySQL, PostgreSQL, MariaDB, and Aurora, and **require backups to be enabled**. Each replica has its own DNS endpoint. We can create read replicas from a Multi-AZ source database, promote a replica to a standalone database (breaking replication), or create a replica in another region.
- For caching, we can use [Amazon ElastiCache](https://en.wikipedia.org/wiki/Amazon_ElastiCache), which supports Memcached and Redis.
- RDS runs on virtual machines, but we cannot access them directly.
- **Encryption at rest** with AWS KMS is supported for MySQL, Oracle, SQL Server, PostgreSQL, MariaDB, and Aurora. Backups, replicas, and snapshots are encrypted as well.

## Backups

Automated backups let you recover your database to any point in time within a retention period of one to 35 days. They take a full daily snapshot and store transaction logs throughout the day. During recovery, AWS selects the most recent daily backup and applies the relevant transaction logs. This allows point-in-time recovery down to the second within the retention period.

Automated backups are enabled by default. Backup data is stored in S3, and you get free storage equal to the size of your database. For example, a 10 GB RDS instance includes 10 GB of backup storage.

Backups run during a defined window. Storage I/O may be suspended while your data is backed up, which can increase latency.

## Snapshots

Database snapshots are created manually. Unlike automated backups, they are retained even after you delete the original RDS instance.

## Restoring

Restoring a backup or snapshot creates a new RDS instance with a new DNS endpoint.

## Aurora

Amazon Aurora is a MySQL-compatible relational database that combines the speed and availability of high-end commercial databases with the simplicity and cost-effectiveness of open-source databases. It provides up to five times the performance of MySQL at a lower price for comparable performance.

- Start with 10GB, scales in 10GB increments to 64TB (storage autoscaling).
- Compute resources can scale up to 32vCPUs and 244GB of Memory. It is designed to transparently handle the loss of up to two copies of data without affecting database write availability and up to three copies without affecting read availability.
- It maintains two copies in each Availability Zone, with a minimum of three Availability Zones (six copies of your data).
- Aurora storage is also self-healing. Data blocks and disks are continuously scanned for errors and automatically repaired.
- Backups are always enabled and do not affect database performance.
- We can take snapshots and share them with other AWS accounts.
- 2 types of replicas available: aurora replicas and MySQL replicas. Automated failover is only available with Aurora replicas.

# DynamoDB: NoSQL database service

Amazon DynamoDB is a fast, flexible NoSQL database service for applications that need consistent, single-digit-millisecond latency at any scale. It is fully managed and supports both document and key-value data models. Its flexible data model and reliable performance make it suitable for mobile, web, gaming, ad tech, IoT, and many other applications.

- Data is stored on SSDs.
- Data is replicated across three geographically distinct data centers.
- **Eventually consistent reads** are enabled by default. If an application needs strongly consistent reads, it can enable **Strongly Consistent Reads**.

# Redshift

Amazon Redshift is a fast, fully managed, petabyte-scale [data warehouse](https://en.wikipedia.org/wiki/Data_warehouse) service in the cloud. Customers can start small at $0.25 per hour with no commitments or upfront costs, then scale to a petabyte or more for $1,000 per terabyte per year—less than a tenth of the cost of many other data warehousing solutions.

- It can run as a single node (160 GB) or as a multi-node cluster with a leader node and up to 128 compute nodes.
- It uses advanced compression techniques and can achieve significant compression compared with traditional relational databases, at both the row and column levels. Redshift selects the most appropriate compression scheme.
- It does not require indexes or materialized views, so it uses less space than traditional relational database systems.
- **Massively Parallel Processing (MPP):** Automatically distributes data and query workloads across all nodes.
- **Backups:** The default retention period is one day, with a maximum of 35 days. Redshift attempts to maintain at least three copies of your data. It can also replicate snapshots asynchronously to S3 in another region for disaster recovery.
- **Pricing:** Based on compute node hours (not leader node hours), backups, and data transfers.
- **Security:** Data is encrypted in transit with SSL and at rest, as with EC2.
- Available in one Availability Zone only.

# ElastiCache

Amazon ElastiCache makes it easy to deploy, operate, and scale an in-memory cache in the cloud. **It can improve database and web application performance by letting applications retrieve information from a fast, managed cache instead of relying entirely on slower, disk-based databases.**
- It supports two open-source in-memory caching engines: [Memcached](https://memcached.org/) and [Redis](https://redis.io/).

| Requirement | Memcached | REDIS |
| ------------- | ------------- | ------------- |
| Simple Cache to offload DB | YES | YES |
| Ability to scale horizontally | YES | NO |
| **Multi-Threaded performance** | YES | NO |
| Advanced data types | NO | YES |
| Ranking/Sorting data sets | NO | YES |
| Pub/Sub capabilities | NO | YES |
| Persistence | NO | YES |
| **Multi-AZ** | NO | YES |
| **Backup & Restore Capabilities** | NO | YES |


# Route53

- Elastic Load Balancers do not have predefined IPv4 addresses; resolve them using a DNS name.
- A **CNAME** record maps one name to another. Use it only when no other records exist for that name.
- An **ALIAS** record maps one name to another and can coexist with other records for that name. Use it to alias the root domain (apex zone).
- Common DNS record types include:

| Record Type | Description |
| ------------- | ------------- |
| A | Host Address |
| AAAA | IPv6 host address |
| ALIAS | Auto resolved alias |
| CNAME | Canonical name for an alias |
| MX | Mail eXchange |
| NS | Name Server |
| PTR | Pointer |
| SOA | Start Of Authority |
| SRV | Location of service |
| TXT | Descriptive text |

## Register a New Domain
1. Go to **Route 53 > Register Domain**.
2. Search for the domain.
3. Enter the registrant's contact information.
4. Purchase the domain.

Domain registration can take anywhere from a few hours to three days.

## Routing Policies

First, let's configure a routing policy:
1. Go to **Route 53 > Your Domain**.
2. Create a record set.
3. Select the DNS record type.

We can also configure health checks for individual record sets. If a record set fails a health check, Route 53 removes it until it passes again. We can configure SNS notifications to alert us when a health check fails.

- Simple Routing Policy

One record can contain multiple IP addresses. If you specify **multiple values in a record**, Route 53 returns them in a random order.

- Weighted Routing Policy

This policy splits traffic according to assigned weights. For example, we can send 10% of traffic to US-EAST-1 and 90% to EU-WEST-1.

- Latency Routing Policy

Routes traffic based on the lowest network latency for the end user (that is, the region that provides the fastest response).

To use latency-based routing, create a latency record set for the EC2 or ELB resource in each region hosting your website.

- Failover Routing Policy

Use this policy to create an active/passive setup. For example, the primary site could be in EU-WEST-2 and the disaster-recovery site in AP-SOUTHEAST-2. Route 53 monitors the primary site's health using health checks.

- Geolocation Routing Policy

Routes traffic based on the end user's location.

- Geoproximity Routing Policy (Traffic Flow Only)

Geoproximity routing sends traffic to resources based on the geographic locations of users and resources. We can route more or less traffic to a resource by specifying a bias. A bias expands or shrinks the geographic region from which traffic is routed to that resource.

- Multivalue Answer Routing Policy

This policy configures Route 53 to return multiple values, such as IP addresses for web servers, in response to DNS queries. We can specify multiple values for almost any record, and multivalue answer routing can check each resource's health so that Route 53 returns only healthy values.

It is similar to simple routing but adds health checks for each record set.

# VPC: Virtual Private Cloud

A VPC lets us provision a logically isolated section of our infrastructure where we can launch AWS resources in a virtual network we define. We control the network environment, including the IP address range, subnets, route tables, and network gateways. We can also create a hardware VPN connection between our corporate data center and VPC, extending the data center into the AWS cloud.

![AWS VPN]({{ site.url }}{{ site.baseurl }}/images/aws-vpn-1.png)

- Launch instances in a subnet (one Availability Zone) of your choice.
- Assign custom IP address ranges to each subnet.
- Configure route tables between subnets.
- Create an internet gateway and attach it to the VPC.
- Gain more control over the security of your AWS resources.
- Configure instance security groups.
- Configure subnet network access control lists (ACLs).
- Conduct penetration testing without engaging AWS.
- By default, each AWS Region allows five VPCs.

To visualize IP address ranges, use [CIDR.xyz](http://cidr.xyz/).

## Default VPC vs Custom VPC

- The default VPC is user-friendly and lets you deploy instances immediately.
- All subnets in the default VPC have a route to the internet.
- Each EC2 instance has both a public and private IP address.

## VPC Peering (VPC <--> VPC)

VPC peering connects two VPCs through a direct network route using private IP addresses. Instances behave as if they were on the same private network. We can peer VPCs across AWS accounts or within the same account. Peering uses a star configuration: one central VPC can peer with four others, but peering is not transitive.

## How-To

1. Go to **VPC > Your VPCs > Create VPC**.
2. Enter the IPv4 CIDR block and tenancy, then click **Create**.

No subnets or internet gateways have been created yet. A route table, network ACLs, and security groups have been created. Security groups cannot span VPCs.

3. Go to **Subnets > Create Subnet**.
4. Name the subnet, select the VPC and Availability Zone, and enter the IPv4 CIDR block. Then click **Create**.

By default, subnets do not assign public IP addresses. To enable this, select the subnet, open **Actions**, and enable automatic public IP assignment. Amazon reserves five IP addresses in each subnet.

5. Go to **Internet Gateways > Create Internet Gateway**.
6. Name the gateway and click **Create**.
7. Select the gateway, open **Actions**, and attach it to the VPC. Only one VPC can be attached to an internet gateway.

At this point, all our VPCs are public because of their routes. Let's change that:

8. Go to **Route Tables**, select the route table, and open **Routes**.
9. Edit the routes.
10. Set the destination (any IP) and target internet gateway.
11. Go to **Subnet Associations**.
12. Edit the associations and select the subnet that should be public.

Now we cannot SSH to our private EC2 instance from the public subnet.

13. Go to **EC2 > Security Groups > Create Security Group**.
14. Select the VPC, choose **All ICMP** as the protocol, and set the public subnet as the source.
15. Select the VPC, choose **SSH**, and set the private subnet as the source.
16. Change the security group assigned to the EC2 instance.

## How to connect to our instances?

To install or update software, we can use Network Address Translation:
### Network Address Translation (NAT): NAT Instance or NAT Gateway

This lets private instances download software (for example, with `yum`) without being exposed publicly. We can configure a **NAT instance** to provide this access. The NAT instance communicates with a **NAT Gateway**, so we need to change the source/destination check and route traffic through the NAT gateway.

Go to **VPC > Create NAT Gateway > Create**. Select the public subnet and allocate an Elastic IP address. Then go to **VPC > Routes** and add a route directing the required IP traffic to the NAT gateway.

**About NAT instance:**
- NAT instances must be in a public subnet.
- The private subnet needs a route to the NAT instance.
- The amount of traffic a NAT instance can handle depends on its size. If it becomes a bottleneck, increase the instance size.
- We can achieve high availability with Auto Scaling groups, multiple subnets in different AZs, and a failover automation script.

**About NAT gateway:**
- NAT Gateways are redundant within an Availability Zone. Use one NAT gateway per zone.
- Preferred for enterprise workloads.
- Starts at 5 Gbps and currently scales up to 45 Gbps.
- Does not need patching.
- Is not associated with security groups.
- Is automatically assigned a public IP address.
- Does not require disabling the source/destination check.
- For high availability, create a NAT gateway in each Availability Zone.

### Bastion
- A bastion host is used to administer EC2 instances securely (using SSH or RDP). Bastions are called "jump boxes" in Australia.
- We cannot use a NAT Gateway as a Bastion host. 

### Direct Connect

AWS Direct Connect makes it easy to establish a dedicated network connection from your premises to AWS. This private connectivity between AWS and your data center, office, or colocation environment can reduce network costs, increase bandwidth, and provide a more consistent network experience than internet-based connections.

### VPC Endpoint

An interface endpoint is an elastic network interface with a private IP address that serves as an entry point for traffic destined for a supported service.

A VPC endpoint lets you privately connect your VPC to supported AWS services and services powered by PrivateLink without an internet gateway, NAT device, VPN connection, or AWS Direct Connect. Instances in your VPC do not need public IP addresses to communicate with these services. Traffic between your VPC and the service remains on the Amazon network.

Endpoints are virtual devices. They are horizontally scaled, redundant, and highly available VPC components that let instances communicate with services without adding availability risks or bandwidth constraints to network traffic.

- There are two types: interface and gateway.
- Gateway endpoints currently support S3 and DynamoDB.

## Network Access Control Lists (ACL)

Network ACLs work like security groups for one or more subnets in your VPC. We can add allow or deny rules. The default VPC includes a default network ACL that allows all inbound and outbound traffic.

By default, a custom network ACL denies all inbound and outbound traffic until we add rules. Each subnet in a VPC must be associated with a network ACL. If we do not explicitly associate one, the subnet is automatically associated with the default network ACL.

To block IP addresses, we need to use ACLs rather than security groups.

- A network ACL can be associated with multiple subnets, but each subnet can be associated with only one ACL.
- Network ACL rules are evaluated in order, starting with the lowest-numbered rule.
- Network ACLs have separate inbound and outbound rules, and each rule can allow or deny traffic.
- Network ACLs are stateless. Responses to allowed inbound traffic are subject to outbound rules, and vice versa.

## VPC Flow Logs

VPC Flow Logs capture information about IP traffic to and from network interfaces in your VPC. The data is stored in Amazon CloudWatch Logs, where we can view and retrieve it.

- Flow Logs can be created at three levels: VPC, subnet, or network interface.
- You cannot enable Flow Logs for a peered VPC unless the peer VPC is in your account.
- You cannot tag a Flow Log.
- After creating a Flow Log, you cannot change its configuration. For example, you cannot associate a different IAM role with it.
- Not all IP traffic is monitored; most internal AWS traffic is excluded.

# Scripting

We can build an entire architecture programmatically. AWS provides two options: (1) CloudFormation and (2) Elastic Beanstalk.

Elastic Beanstalk lets you quickly deploy and manage applications in the AWS Cloud without managing the underlying infrastructure. Upload your application, and Elastic Beanstalk handles capacity provisioning, load balancing, scaling, and application health monitoring.

# SQS: Distributed Queue System

Amazon SQS is a web service that provides a message queue for storing messages while they wait to be processed. It lets application components reliably queue messages produced by one component for consumption by another. A queue is a temporary repository for messages awaiting processing.

SQS decouples application components so they can run independently and simplifies message management. Any component in a distributed application can store messages in a durable queue. Messages can contain up to **256 KB** of text in any format, and any component can retrieve them through the Amazon SQS API.

The queue acts as a buffer between the component producing data and the component processing it. This helps when a producer generates work faster than a consumer can process it, or when either component is only intermittently connected to the network.

Types of queues:
- **Standard (default):** Supports a nearly unlimited number of transactions per second and guarantees that each message is delivered at least once.
- **FIFO (first-in, first-out):** Preserves the order in which messages are sent and received and supports exactly-once processing. It also supports message groups.

Messages can remain in a queue for one minute to 14 days; the default retention period is four days. If a consumer does not handle a message before the **visibility timeout** expires (up to 12 hours), the message becomes available to another consumer.

SQS supports long polling, which retrieves messages when they are available instead of repeatedly using short polling.

# SWF: Simple Work Flow Service

Amazon SWF is a web service for coordinating work across distributed application components. It supports use cases such as media processing, web application back ends, business workflows, and analytics pipelines. A workflow consists of tasks, which can be performed by executable code, web service calls, human actions, or scripts.

- The retention period can be up to one year.
- SWF ensures that a task is assigned only once and is not duplicated (SQS can deliver duplicate messages).
- SWF tracks all tasks and events in an application; SQS does not.

The main concepts are:
- **Workflow starters:** Triggers that initiate a workflow.
- **Deciders:** Control the flow of activity tasks. When a task completes or fails, a decider determines what happens next.
- **Activity workers:** Carry out activity tasks.
- **Domain:** A collection of related workflows.

# SNS: Simple Notification Service

Amazon SNS is a web service for sending notifications from the cloud. It provides a scalable, flexible, and cost-effective way to publish messages from an application and deliver them to subscribers or other applications.

- **Push notifications:** For devices running Android, Apple, Windows, Fire OS, and other platforms.
- Notifications can also be delivered by SMS, email, SQS queues, or HTTP endpoints.
- Messages are stored across multiple Availability Zones to help prevent loss.
- Uses an inexpensive, pay-as-you-go model with no upfront costs.

SNS lets you group recipients using topics. A topic is an access point where recipients can subscribe to copies of the same notification. One topic can deliver messages to multiple endpoint types, such as iOS devices, Android devices, and SMS. When we publish to a topic, SNS sends an appropriately formatted copy to each subscriber.

# Elastic Transcoder

Elastic Transcoder is a cloud-based media transcoding service. It converts media files from their original format into formats that play on smartphones, tablets, PCs, and other devices. It provides presets for popular output formats, so we don't have to guess which settings work best for each device.

- Pay based on the number of minutes transcoded and the output resolution.
- To use it, store media files in S3, trigger an action in Lambda, run Elastic Transcoder, and store the output in S3.

# API Gateway

API Gateway is a fully managed service for publishing, maintaining, monitoring, and securing APIs at any scale.

- Expose HTTPS endpoints for a RESTful API.
- Connect serverlessly to services such as Lambda and DynamoDB.
- Route each API endpoint to a different target.
- Operate efficiently at low cost.
- Scale automatically with traffic.
- Track and control usage with API keys.
- Throttle requests to help prevent attacks.
- Connect to CloudWatch to log requests for monitoring.
- Maintain multiple API versions.

We can enable API caching to reduce the number of calls to an endpoint and improve request latency. When caching is enabled for a stage, API Gateway caches endpoint responses for a specified time to live (TTL), in seconds. It then responds from the cache instead of calling the endpoint.

## Security

- **Cross-site scripting (XSS):** The same-origin policy is an important part of the web application security model. It lets a browser's scripts access data from another page only when both pages have the same origin, helping prevent XSS attacks.

- **CORS:** Cross-origin resource sharing lets a server relax the same-origin policy. It allows a web page to request restricted resources, such as fonts, from a domain other than the one that served the page.

# Kinesis 101

Amazon Kinesis is an AWS platform for streaming data. It makes it easy to ingest and analyze streams and to build custom applications for business needs.

There are three types:

- Kinesis Streams:

Producers (such as devices) send data to Kinesis Streams, where it is retained for 24 hours to seven days. Data is stored in shards. A shard can process five read transactions per second, with a maximum read rate of 2 MB per second, and up to 1,000 write records per second, with a maximum write rate of 1 MB per second (including partition keys). Consumers (such as EC2 instances) analyze the data and can write results to DynamoDB, S3, EMR, or Redshift. A stream's capacity is the sum of the capacities of its shards.

- Kinesis Firehose:

Producers (such as devices) send data to Kinesis Firehose, which can process it with Lambda and store it in S3 or another destination. Firehose does not provide data persistence.

- Kinesis Analytics:

This combines Streams with Firehose.

# Cognito: Web Identity Federation

Web Identity Federation lets users access AWS resources after they authenticate with a web-based identity provider such as Amazon, Facebook, or Google.

- Supports sign-up and sign-in for your applications.
- Supports access for guest users.
- Acts as an identity broker between your application and web identity providers, so you don't need to write additional code.
- Synchronizes user data across multiple devices.
- Recommended for mobile applications that use AWS services.

Cognito brokers authentication between the application and Facebook or Google, then provides temporary credentials mapped to an IAM role. The application does not need to embed or store AWS credentials on the device, and users get a seamless experience across their mobile devices.

**User Pools** are directories that manage sign-up and sign-in for mobile and web applications. Users can sign in directly or through Facebook, Amazon, or Google. Cognito acts as an identity broker between the identity provider and AWS. Successful authentication generates a JSON Web Token.

**Identity Pools** provide temporary AWS credentials for accessing services such as S3 or DynamoDB.

## Synchronisation

Cognito tracks the association between a user identity and the devices they sign in from. To provide a seamless user experience, it uses Push Synchronization to update and synchronize user data across devices. Cognito uses SNS to notify all devices associated with a user identity whenever cloud data changes.

# Lambda

AWS Lambda is a compute service where you upload code and create a Lambda function. Lambda provisions and manages the servers that run your code, so you don't have to worry about operating systems, patching, or scaling. Lambda scales **out** automatically. Supported languages include Node.js, Java, Python, C#, Go, and PowerShell. AWS X-Ray can help troubleshoot Lambda functions.

The ratio of cores to memory has changed over time for Lambda instances. Like EC2 and ECS, Lambda supports hyper-threading on one or more virtual CPUs when your code can use it.

Lambda can be triggered in two ways:
- **Event-driven:** In response to events, such as changes to data in an S3 bucket or a DynamoDB table.
- **On demand:** In response to HTTP requests through API Gateway or API calls made with AWS SDKs.

One Lambda function can trigger other Lambda functions.

## Pricing

**By number of requests:** The first one million requests are free. After that, the cost is $0.20 per one million requests.

**By duration:** Calculated from when your code starts executing until it returns or otherwise terminates, rounded up to the nearest 100 ms. The price depends on the memory allocated to your function. You are charged $0.00001667 for each GB-second used.
