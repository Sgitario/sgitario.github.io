---
layout: post
title: JPA + Hibernate Cascade Scenarios
date: 2016-08-11
tags: [ Hibernate ]
---
After experimenting with entity relationships in Hibernate, I wanted to document the cascade options and some scenarios for each one. At the end of this post, you'll find a table mapping Hibernate cascade types to JPA and a link to the source code on GitHub.

In this example, we use only a many-to-one relationship: a role can have many users, and a user can have only one role.

```java
package com.sgitario.hibernate.cascade.entities;

import javax.persistence.Column;
import javax.persistence.Entity;
import javax.persistence.GeneratedValue;
import javax.persistence.Id;
import javax.persistence.JoinColumn;
import javax.persistence.ManyToOne;

@Entity
public class UserWithNoCascade {
 private Integer id;
 private String firstname;
 private String lastname;

 /** Omit Constructor **/

 @Id
 @GeneratedValue
 public Integer getId() {
  return id;
 }

 /** Omit Setters **/

 @Column(name = "C_FIRSTNAME")
 public String getFirstname() {
  return firstname;
 }

 @Column(name = "C_LASTNAME")
 public String getLastname() {
  return lastname;
 }

 /**
  * Relationship
  */

 private Role role;

 @ManyToOne
 @JoinColumn(name = "role")
 public Role getRole() {
  return role;
 }

 public void setRole(Role role) {
  this.role = role;
 }

}
```

# None Cascade

This is the scenario:
```java
 @Test
 public void scenario() {
  UserWithNoCascade user = new UserWithNoCascade("Dave", "Matthews");
  user.setRole(saveRole(new Role("Manager"))); // 1 save action: 1 insert
  user = saveUser(user); // 1 save action: 1 insert

  user.setFirstname("New Name 2");
  user = saveUser(user); // 1 save action: 2 queries, 1 update
  user.getRole().setRoleName("Employer 2");
  saveRole(user.getRole()); // 1 save action: 1 query, 1 update
 }
```

``` plain
Queries: 
*****: Saving Role
Hibernate: call next value for hibernate_sequence
Hibernate: insert into Role (C_ROLE_NAME, id) values (?, ?)
*****: Saving User
Hibernate: call next value for hibernate_sequence
Hibernate: insert into UserWithNoCascade (C_FIRSTNAME, C_LASTNAME, role, id) values (?, ?, ?, ?)
*****: Saving User #1
Hibernate: select userwithno0_.id as id1_3_0_, userwithno0_.C_FIRSTNAME as C_FIRSTN2_3_0_, userwithno0_.C_LASTNAME as C_LASTNA3_3_0_, userwithno0_.role as role4_3_0_ from UserWithNoCascade userwithno0_ where userwithno0_.id=?
Hibernate: select role0_.id as id1_0_0_, role0_.C_ROLE_NAME as C_ROLE_N2_0_0_ from Role role0_ where role0_.id=?
Hibernate: update UserWithNoCascade set C_FIRSTNAME=?, C_LASTNAME=?, role=? where id=?
*****: Saving Role
Hibernate: select role0_.id as id1_0_0_, role0_.C_ROLE_NAME as C_ROLE_N2_0_0_ from Role role0_ where role0_.id=?
Hibernate: update Role set C_ROLE_NAME=? where id=?
```

Without cascading, you must save or update the parent and child entities separately each time you make a change. After a save or update, both entities are re-added to the persistence context (see #1).

# Persist Cascade

This is the relationship in the entity:

```java
 @ManyToOne(cascade = CascadeType.PERSIST)
 @JoinColumn(name = "role")
 public Role getRole() {
  return role;
 }
```

This is the scenario:

```java
 @Test
 public void scenario() {
  UserWithPersistCascade user = new UserWithPersistCascade("Dave", "Matthews");
  user.setRole(new Role("Manager"));
  user = saveUser(user); // 1 save action: 2 inserts

  user.setFirstname("New Name 1");
  user = saveUser(user); // 1 save action: 2 queries, 1 update
  user.getRole().setRoleName("Employer 1");
  saveRole(user.getRole()); // 1 save action: 1 query, 1 update
 }
```

Queries:
``` plain
*****: Saving User #1
Hibernate: call next value for hibernate_sequence
Hibernate: call next value for hibernate_sequence
Hibernate: insert into Role (C_ROLE_NAME, id) values (?, ?)
Hibernate: insert into UserWithPersistCascade (C_FIRSTNAME, C_LASTNAME, role, id) values (?, ?, ?, ?)
*****: Saving User #2
Hibernate: select userwithpe0_.id as id1_4_0_, userwithpe0_.C_FIRSTNAME as C_FIRSTN2_4_0_, userwithpe0_.C_LASTNAME as C_LASTNA3_4_0_, userwithpe0_.role as role4_4_0_ from UserWithPersistCascade userwithpe0_ where userwithpe0_.id=?
Hibernate: select role0_.id as id1_0_0_, role0_.C_ROLE_NAME as C_ROLE_N2_0_0_ from Role role0_ where role0_.id=?
Hibernate: update UserWithPersistCascade set C_FIRSTNAME=?, C_LASTNAME=?, role=? where id=?
*****: Saving Role #2
Hibernate: select role0_.id as id1_0_0_, role0_.C_ROLE_NAME as C_ROLE_N2_0_0_ from Role role0_ where role0_.id=?
Hibernate: update Role set C_ROLE_NAME=? where id=?
```

With persist cascade, the related entities are persisted when the parent is persisted (#1), but they are not updated when the parent is updated (#2).

# Merge Cascade

This is the relationship in the entity:
```java
 @ManyToOne(cascade = CascadeType.MERGE)
 @JoinColumn(name = "role")
 public Role getRole() {
  return role;
 }
```

This is the scenario:
```java
 @Test
 public void scenario() {
  UserWithMergeCascade user = new UserWithMergeCascade("Dave", "Matthews");
  Role role = saveRole(new Role("Manager")); // 1 save action: 1 insert
  user.setRole(role);
  user = saveUser(user);// 1 save action: 1 insert

  user.setFirstname("New Name 1");
  user.getRole().setRoleName("Employer 1");
  user = saveUser(user);// 1 save action: 1 query, 2 updates
 }
```

Queries:
``` plain
*****: Saving Role
Hibernate: call next value for hibernate_sequence
Hibernate: insert into Role (C_ROLE_NAME, id) values (?, ?)
*****: Saving User
Hibernate: call next value for hibernate_sequence
Hibernate: insert into UserWithMergeCascade (C_FIRSTNAME, C_LASTNAME, role, id) values (?, ?, ?, ?)
*****: Saving User #1
Hibernate: select userwithme0_.id as id1_2_1_, userwithme0_.C_FIRSTNAME as C_FIRSTN2_2_1_, userwithme0_.C_LASTNAME as C_LASTNA3_2_1_, userwithme0_.role as role4_2_1_, role1_.id as id1_0_0_, role1_.C_ROLE_NAME as C_ROLE_N2_0_0_ from UserWithMergeCascade userwithme0_ left outer join Role role1_ on userwithme0_.role=role1_.id where userwithme0_.id=?
Hibernate: update Role set C_ROLE_NAME=? where id=?
Hibernate: update UserWithMergeCascade set C_FIRSTNAME=?, C_LASTNAME=?, role=? where id=?
```

With merge cascade, the child entities are updated when the parent entity is merged or saved (see #1).

# Remove Cascade

This is the relationship in the entity:
```java
 @ManyToOne(cascade = CascadeType.REMOVE)
 @JoinColumn(name = "role")
 public Role getRole() {
  return role;
 }
```

This is the scenario:
```java
 @Test
 public void scenario() {
  UserWithRemoveCascade user = new UserWithRemoveCascade("Dave", "Matthews");
  Role role = new Role("Manager");
  role = saveRole(role);
  user.setRole(role);
  user = saveUser(user);

  deleteUser(user);
 }
```

Queries:
``` plain
*****: Saving Role
Hibernate: call next value for hibernate_sequence
Hibernate: insert into Role (C_ROLE_NAME, id) values (?, ?)
*****: Saving User
Hibernate: call next value for hibernate_sequence
Hibernate: insert into UserWithRemoveCascade (C_FIRSTNAME, C_LASTNAME, role, id) values (?, ?, ?, ?)
*****: Removing User #1
Hibernate: select userwithre0_.id as id1_4_0_, userwithre0_.C_FIRSTNAME as C_FIRSTN2_4_0_, userwithre0_.C_LASTNAME as C_LASTNA3_4_0_, userwithre0_.role as role4_4_0_ from UserWithRemoveCascade userwithre0_ where userwithre0_.id=?
Hibernate: select role0_.id as id1_0_0_, role0_.C_ROLE_NAME as C_ROLE_N2_0_0_ from Role role0_ where role0_.id=?
Hibernate: delete from UserWithRemoveCascade where id=?
Hibernate: delete from Role where id=?
```

With remove cascade, the child entities are removed when the parent is deleted (see #1). This cascade is intended for deleting parent entities. Removing a relationship—for example, calling `list.remove(x)`—is a different scenario; for that, we can use orphan removal.

```java
 @OneToMany(cascade = CascadeType.REMOVE, orphanRemoval = true)
 @JoinColumn(name = "roles")
 public List getRoles() {
  return roles;
 }
```

# More Cascade options
From JPA:
- ALL: Includes all cascade types.
- DETACH: Detaches all child entities when the parent entity is manually detached. This may require additional queries.
- REFRESH: When the entity manager holds references to the parent entity in memory and the parent is refreshed, those references and its child relationships are refreshed from the database.

From Hibernate, the more popular JPA provider, there are some more options:
- SAVE_ACTION: Used when the Hibernate session is called with `saveOrUpdate`.
- REPLICATE: Used when the parent entity's state needs to be mirrored between two distinct data sources.
- LOCK: See more about this lock and its use cases here.

# Conclusion
Consider the implications of each cascade type. Choosing the wrong one can cause many unnecessary database queries.

Source code on [GitHub](https://github.com/Sgitario/Java-Hibernate-Examples)
