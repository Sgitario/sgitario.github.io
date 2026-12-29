---
layout: post
title: Angular 7 Getting Started
date: 2018-11-05
tags: [ Javascript, Angular ]
---

[Angular](https://angular.io/) is a JavaScript framework for building reactive single-page applications. Angular is written in [TypeScript](https://www.typescriptlang.org/), which provides features for building more robust and complex applications. Since browsers do not execute TypeScript directly, we compile it to JavaScript.

# Installation

First, we'll install Angular. We need Node.js and the *npm* package manager on our computer.

**- Install Angular CLI:**
``` bash
> npm install -g @angular/cli
```

Output:
``` plain
/usr/local/bin/ng -> /usr/local/lib/node_modules/@angular/cli/bin/ng
+ @angular/cli@7.0.4
updated 1 package in 7.28s
```

**- *ng* command for new projects:**
``` bash
ng new my-first-app
```

For this project, we chose not to install Angular routing and will use CSS for styles.

Finally, run the app using:

``` bash
> cd my-first-app
> ng serve
```

**- Install Bootstrap for styling:**
``` bash
> npm install --save bootstrap@3
```

Then edit the `angular.json` file to add the Bootstrap library:

```json
"styles": [
"node_modules/bootstrap/dist/css/bootstrap.min.css",
"src/styles.css"
],
```

# Introduction

Angular is a modular framework. Each module is composed of components. Modules are typically stored under `src/<module-name>`. For our new `app` module, we create `src/app/app.module.ts`:

```js
import { BrowserModule } from '@angular/platform-browser';
import { NgModule } from '@angular/core';

import { AppComponent } from './app.component';

@NgModule({
  declarations: [
    AppComponent
  ],
  imports: [
    BrowserModule
  ],
  providers: [],
  bootstrap: [AppComponent]
})
export class AppModule { }
```

Where:
- *declarations*: Registers our custom components.
- [*imports*](https://angular.io/guide/feature-modules): Imports modules used by this module.
- [*providers*](https://angular.io/guide/providers): Registers providers that Angular uses to resolve dependencies.
- *bootstrap*: Lists the components available at startup.

This module declares one component, defined in `src/app/app.component.ts`:

```js
import { Component } from '@angular/core';

@Component({
  selector: 'app-root',
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.css']
})
export class AppComponent {
  myField = 'my-first-app';
}
```

The *selector* field must match the element used in the HTML. Selectors work like CSS selectors: use `.myClass` for a class or `#myId` for an ID.

The *templateUrl* field points to the file containing the component's HTML template, `app.component.html`:

```html
<h1>{{ myField }}</h1>
```

Finally, register the module in the `main.ts` TypeScript file:

```ts
import { enableProdMode } from '@angular/core';
import { platformBrowserDynamic } from '@angular/platform-browser-dynamic';

import { AppModule } from './app/app.module';
import { environment } from './environments/environment';

if (environment.production) {
  enableProdMode();
}

platformBrowserDynamic().bootstrapModule(AppModule)
  .catch(err => console.error(err));
```

**The *bootstrapModule* field tells Angular to start with this module.**

Angular inserts the component's HTML in place of the `<app-root>` element in `index.html`:

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>MyFirstApp</title>
  <base href="/">

  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="icon" type="image/x-icon" href="favicon.ico">
</head>
<body>
  <app-root></app-root>
</body>
</html>
```

When we run the application, the development server adds the JavaScript bundles to `index.html`.

# Basics

## Components

Let's create a component that is used only by another component, so it does not need to be bootstrapped at startup.

Let's create a *ServerComponent*:

*src/app/server/server.component.ts*
```ts
import { Component } from "@angular/core";

@Component({
    selector: 'app-server',
    templateUrl: './server.component.html'
})
export class ServerComponent {
}
```

*src/app/server/server.component.html*
```html
<p class="myStyle">Hello New Component</p>
```

We can avoid creating a separate HTML file by using the *template* field instead of *templateUrl*:

*src/app/server/server.component.ts*
```ts
import { Component } from "@angular/core";

@Component({
    selector: 'app-server',
	template: `
	<p class="myStyle">Hello New Component</p>
	`
})
export class ServerComponent {
}
```

Next, edit the *AppModule* to register the new *ServerComponent*:

*src/app/app.module.ts*
```ts
import { BrowserModule } from '@angular/platform-browser';
import { NgModule } from '@angular/core';

import { AppComponent } from './app.component';
import { ServerComponent } from './server/server.component'; // declare our new component

@NgModule({
  declarations: [
    AppComponent, ServerComponent // add our new component
  ],
  imports: [
    BrowserModule
  ],
  providers: [],
  bootstrap: [AppComponent]
})
export class AppModule { }
```

Now let's use the component inside an existing component:

```html
<h1>{{ myField }}</h1>
<hr>
<app-server></app-server>
```

What about styling? Let's add a style for our component:

*src/app/server/server.component.ts*
```ts
import { Component, OnInit } from "@angular/core";

@Component({
    selector: 'app-server',
    templateUrl: './server.component.html',
    styleUrls: [ './server.component.css' ] // add new style
})
export class ServerComponent {
}
```

*src/app/server/server.component.css*
```css
.myStyle {
    color: red;
}
```

The same styling can also be defined inline:

*src/app/server/server.component.ts*
```ts
import { Component, OnInit } from "@angular/core";

@Component({
    selector: 'app-server',
    templateUrl: './server.component.html',
	styles: [ `
		.myStyle {
			color: red;
		}
	` ] // add new style
})
export class ServerComponent {
}
```

### View Encapsulation
Styles defined in the *@Component.styles* field apply only to the current component; they are not inherited as they would be in regular CSS. We can disable view encapsulation like this:

```ts
import { Component, ViewEncapsulation } from "@angular/core";

@Component({
    selector: 'app-server',
    templateUrl: './server.component.html',
    styleUrls: [ './server.component.css' ],
    encapsulation: ViewEncapsulation.None // Emulated is set by default.
})
export class ServerComponent {
}
```

### Extra: Create Template Component Using CLI

This command creates all the files needed for a new component under `src/app`:

``` bash
> ng generate component myComponentName
```

## DataBinding

**- String Interpolation:**
If a component variable is not a string, Angular converts it to a string automatically. This is why the feature is called "String Interpolation."
*src/app/server/server.component.html*

```html
<p>Hello {{ name }}</p>
<p>Your age is {{ age }}</p>
<p>So you're {{ isOld() }}</p>
```

*src/app/server/server.component.ts*
```ts
// ...
export class ServerComponent {
	name = 'Jose';
	age: number = 32;
	
	isOld() {
		return this.age > 40 ? "old": "still young";
	}
}
```

We can still transform values after interpolation. For example, if we have a timestamp in milliseconds, how can we display it as a formatted date? That's what [pipes](https://angular.io/guide/pipes) are for:

```html
<p>My birthday is {{ birthdayInMillis | date:"dd/MM/yyyy" }} </p>
```

Pipes transform values for display, and we can chain as many as needed. See how to create custom pipes [here](https://angular.io/guide/pipes#custom-pipes).

**- Property Binding:**
Property binding lets us set DOM properties on HTML elements, such as *class* or *style*. For example, let's disable a button:

*src/app/property-binding/property-binding.component.html*
```html
<button [disabled]="allowButtonDisabled">Add</button>
```

Note that *allowButtonDisabled* is an expression. We can use expressions such as `!allowButtonDisabled` or `allowButtonDisabled != true ? false : true`, or call a component method.

*src/app/property-binding/property-binding.component.ts*
```ts
// ...
export class PropertyBindingComponent {
  allowButtonDisabled = true;

  constructor() {
    setTimeout(() => {
      this.allowButtonDisabled = false;
    }, 4000);
  }

}
```

[This list](https://developer.mozilla.org/en-US/docs/Web/API/Element) contains all the properties we can bind.

**- Event Binding:**
Event binding maps events from an HTML element to the component.

*src/app/event-binding/event-binding.component.html*
```html
<p> {{ eventBindingWorking }}</p>

<button (click)="onMakeItWork()">Make it work</button>
```

*src/app/event-binding/event-binding.component.ts*
```ts
// ...
export class EventBindingComponent {

  eventBindingWorking = "Not working...";

  onMakeItWork() {
    this.eventBindingWorking = "It worked!";
  }
}
```

[This list](https://developer.mozilla.org/en-US/docs/Web/Events) contains all the events we can bind.

**- Local References to View:**

We can also reference HTML elements from the component using `#` followed by a name:

```html
<input type="text" #serverNameInput/>
<button (click)="myMethod(serverNameInput)">Click</button>
```

```ts
myMethod(serverNameInput) {
  console.log("Local reference is:" + serverNameInput.value);
}
```

Alternatively, we can reference an element in the component using the *@ViewChild* decorator:

```html
<input type="text" #serverNameInput/>
<button (click)="myMethod()">Click</button>
```

```ts
@ViewChild() serverNameInput; // we could type this local to HtmlInputElement in Angular Core.

myMethod() {
  console.log("Local reference is:" + this.serverNameInput.value);
}
```

To reference a collection of HTML elements, we use the *@ViewChildren* decorator:

```ts
@ViewChild() serverNameInputs;
```

Finally, we can reference projected content with the *@ContentChild* or *@ContentChildren* decorators:
```ts
@ContentChild() myComponent: MyComponentClass;
```

**- Two-Way-Binding:**

Two-way binding combines input and output bindings:

*src/app/two-way-binding/two-way-binding.component.html*

```html
<p>{{ serverName }}</p>
<input type="text" [(ngModel)]="serverName">
```

*src/app/two-way-binding/two-way-binding.component.ts*
```ts
// ...
export class TwoWayBindingComponent {
  serverName = "Testserver";
}
```

The *serverName* field is updated in both directions without any additional logic.

**We need to import the *FormsModule* in the App module:**

*src/app/app.module.ts*
```ts
// ...
import { FormsModule } from '@angular/forms'; 

@NgModule({
  // ...
  imports: [
	// ...
	FormsModule 
  ],
  // ...
})
export class AppModule { }
```

## Directives

Directives let us manipulate DOM elements. Angular has three types of directives:

- [Attribute Directives](https://angular.io/guide/attribute-directives)
- [Structural Directives](https://angular.io/guide/structural-directives)
- [Component directives](https://angular.io/guide/dynamic-component-loader)

Let's see a few examples.

**- ngIf:**

This structural directive shows or hides an element based on a condition. To use it, mark the element with `*ngIf`.

*src/app/directives/directives.component.html*
```html
<input type="text" [(ngModel)]="serverName">
<p *ngIf="serverName != ''">Server Name is {{ serverName }}</p>
```

*src/app/directives/directives.component.ts*
```ts
// ...
export class DirectivesComponent {
  serverName = '';
}
```

What about the `else` branch? We can use a template when the condition is false:

*src/app/directives/directives.component.html*
```html
<input type="text" [(ngModel)]="serverName">
<p *ngIf="serverName != ''; else noServer">Server Name is {{ serverName }}</p>
<ng-template #noServer>
  <p>No server!</p>
</ng-template>
```

**- ngStyle:**

Use this attribute directive to apply styles based on a condition. Bind it as `[ngStyle]`.

*src/app/directives/directives.component.html*
```html
<p [ngStyle]="{backgroundColor: serverStatus == 'online' ? 'green' : 'red'}">The server is {{ serverStatus }}</p>
```

*src/app/directives/directives.component.ts*
```ts
// ...
export class DirectivesComponent {
  serverStatus = 'offline';

  constructor() {
    this.serverStatus = Math.random() > 0.5 ? 'online' : 'offline';
  }
}
```

To add a CSS class instead, use the *ngClass* attribute directive.

*src/app/directives/directives.component.html*
```html
<p [ngClass]="{ onlineClass: serverStatus === 'online'}">The server is {{ serverStatus }}</p>
```

**- ngFor:**

Use this structural directive to display lists. Mark an element with `*ngFor`, and Angular repeats it for each item in the list.

*src/app/directives/directives.component.html*
```html
<button (click)="addNewServer()">Add Server</button>
<p *ngFor="let server of servers">
  {{server}}
</p>
```

*src/app/directives/directives.component.ts*
```ts
// ...
export class DirectivesComponent {
  servers = [];
  serverIndex = 0;

  addNewServer() {
    this.serverIndex++;
    this.servers.push('Server ' + this.serverIndex);
  }
}
```

## Binding Custom Components

**- Via Property Binding:**

We can also use these directives in custom components, for example, to display a list of posts.

Let's display these posts using a custom component:

*.../post-list/post/post.component.html*
```html
<div class="row">
  <h2>{{ post.title }}</h2>
</div>
<div class="row">
    <div class="col-xs-12">
        <p> {{ post.body }}</p>
    </div>
</div>
```

*.../post-list/post/post.component.ts*
```ts
import { Component, OnInit, Input } from '@angular/core';
import { Post } from '../post.model';
// ...
export class PostComponent {}
  @Input() post: Post;
}
```

The *@Input* decorator tells Angular that this component accepts an input.

Now let's display the list of posts using the *ngFor* directive:

*.../post-list/post-list.component.html*
```html
<div class="row">
  <app-post *ngFor="let post of posts" [post]="post"></app-post>
</div>
```

The *[post]* property binding must match the input property in the component.

*.../post-list/post-list.component.ts*
```ts
// ..
export class PostListComponent {

  posts: Post[] = [
    new Post('Title', 'Description')
  ];
}
```

**- Via Event Binding:**

Let's add posts dynamically using a new `post-edit` component.

*.../post-edit/post-edit.component.html*
```html
<div class="row">
  <label>Title</label>
  <input type="text" [(ngModel)]="newPost.title">
</div>

<div class="row">
  <label>Post</label>
  <input type="text" [(ngModel)]="newPost.body">
</div>


<button (click)="onPostAdded()">Add POST</button>
```

*.../post-edit/post-edit.component.ts*
```ts
import { Component, EventEmitter, Output } from '@angular/core';
import { Post } from '../post-list/post.model';

//...
export class PostEditComponent {

  @Output() postCreated = new EventEmitter<Post>();
  
  newPost = new Post("", "");

  onPostAdded() {
    this.postCreated.emit(this.newPost);
  }

}
```

The *@Output* decorator marks a component's outputs. The *EventEmitter* class from Angular's core package emits events to parent components. We call *emit* to send the data.

*.../post-list/post-list.component.html*
```html
/* .. */
<div class="row">
  <app-post-edit (postCreated)="onPostAdded($event)"></app-post-edit>
</div>
```

This is how we subscribe to the *postCreated* event and invoke the *onPostEvent* method:

*.../post-list/post-list.component.ts*
```ts
// ..
export class PostListComponent {

  posts: Post[];

  onPostAdded(newPost : Post) {
    this.posts.push(newPost);
  }
}
```

# Component Lifecycle

| Step  | Method | Description |
| ------------- | ------------- | ------------- |
| 1 | **ngOnChanges** | Called after a bound input property changes. |
| 2 | **ngOnInit** | Called once the component is initialized. Display not ready yet. Properties ready. |
| 3 | **ngDoCheck** | Called during every change detection run. |
| 4 | **ngAfterContentInit** | Called after content (ng-content) has been projected into view. |
| 5 | **ngAfterContentChecked** | Called every time the projected content has been checked. |
| 6 | **ngAfterViewInit** | Called after the component's view (and child views) has been initialized. |
| 7 | **ngAfterViewChecked** | Called every time the view (and child views) have been checked. |
| 8 | **ngOnDestroy** | Called once the component is about to be destroyed. |

In order to get some practice:

```ts
import { Component, OnInit, OnChanges, SimpleChanges, DoCheck, AfterContentInit, AfterContentCheck, AfterViewInit, AfterViewChecked, OnDestroy } from '@angular/core';

export class MyComponent implements OnInit, OnChanges, DoCheck, AfterContentInit, AfterContentChecked, AfterViewInit, AfterViewChecked, OnDestroy {
  constructor() {
    console.log('constructor called');
  }

  ngOnInit() {
    console.log('ngOnInit called');
  }

  ngOnChanges(changes: SimpleChanges) {
    console.log('ngOnChanges called with: ' + changes);
  }

  ngDoCheck() {
    console.log('ngDoCheck called');
  }

  ngAfterContentInit() {
    console.log('ngAfterContentInit called');
  }

  ngAfterContentChecked() {
    console.log('ngAfterContentChecked called');
  }

  ngAfterViewInit() {
    console.log('ngAfterViewInit called');
  }

  ngAfterViewChecked() {
    console.log('ngAfterViewChecked called');
  }

  ngOnDestroy() {
    console.log('ngOnDestroy called');
  }
} 
```

# Custom Directives

In the Basics section, we introduced directives. Attribute directives change an HTML element's attributes or behavior, while structural directives change the DOM structure.

## Attribute Directive

Let's create a custom attribute directive that highlights text:

First, we'll use the *ng* command to generate the required files:

``` bash
ng generate directive basic-highlight
```

This command generates the following file:

*src/app/basic-highlight.directive.ts*
```ts
import { Directive, ElementRef, OnInit, Renderer2 } from '@angular/core';

@Directive({
  selector: '[appBasicHighlight]'
})
export class BasicHighlightDirective implements OnInit {
  
  constructor(private elementRef: ElementRef, private renderer: Renderer2) {
  }

  ngOnInit(): void {
    this.renderer.setStyle(this.elementRef.nativeElement, 'background-color', 'green');
  }
}
```

*Renderer2* acts as an abstraction between directives and DOM elements. We should use it instead of manipulating *ElementRef* directly. Learn more about *Renderer2* [here](https://alligator.io/angular/using-renderer2/).

The command also registers the directive in the main module:

*src/app/app.module.ts*
```ts
import { NgModule } from '@angular/core';

import { BasicHighlightDirective } from './basic-highlight.directive';

// ...
@NgModule({
  declarations: [
  // ...
    BasicHighlightDirective
  ],
  // ...
})
export class AppModule { }
```

The *@Directive* decorator and its selector tell Angular which elements should receive the directive:

*in any html*
```html
<p appBasicHighlight>This will be highlighted!</p>
```

What if we want to add logic to our directive? We can use the *@HostListener* decorator to listen for mouse events:

*src/app/basic-highlight.directive.ts*
```ts
import { Directive, ElementRef, OnInit, Renderer2, HostListener } from '@angular/core';

@Directive({
  selector: '[appBasicHighlight]'
})
export class BasicHighlightDirective implements OnInit {
  
  constructor(private elementRef: ElementRef, private renderer: Renderer2) {
  }

  // ...

  @HostListener('mouseover') highlight(eventData: Event) {
    this.renderer.setStyle(this.elementRef.nativeElement, 'background-color', 'green');
  }

  @HostListener('mouseleave') unhighlight(eventData: Event) {
    this.renderer.setStyle(this.elementRef.nativeElement, 'background-color', 'blue');
  }
}
```

Another approach is to bind directly to the attribute we want to manipulate:

```ts
import { Directive, HostBinding, HostListener } from '@angular/core';

@Directive({
  selector: '[appBasicHighlight]'
})
export class BasicHighlightDirective {

  @HostBinding('style.backgroundColor') backgroundColor: string = 'blue';

  // ...

  @HostListener('mouseover') highlight(eventData: Event) {
    this.backgroundColor = 'green';
  }

  @HostListener('mouseleave') unhighlight(eventData: Event) {
    this.backgroundColor = 'blue';
  }
}
```

What if we want to make the highlight color configurable? Let's add the *@Input* decorator:

```ts
import { Directive, HostBinding, HostListener, Input } from '@angular/core';

@Directive({
  selector: '[appBasicHighlight]'
})
export class BasicHighlightDirective {

  @Input() highlightColor: String = 'green';
  @HostBinding('style.backgroundColor') backgroundColor: string = this.highlightColor;

  // ...

  @HostListener('mouseover') highlight(eventData: Event) {
    this.backgroundColor = this.highlightColor;
  }

  @HostListener('mouseleave') unhighlight(eventData: Event) {
    this.backgroundColor = 'blue';
  }
}
```

In HTML:
```html
<p appBasicHighlight [highlightColor="'yellow'"]>This will be highlighted!</p>
```

Or we can define a default property as:

```ts
import { Directive, HostBinding, HostListener, Input } from '@angular/core';

@Directive({
  selector: '[appBasicHighlight]'
})
export class BasicHighlightDirective {

  @Input('appBasicHighlight') highlightColor: String = 'green';
  @HostBinding('style.backgroundColor') backgroundColor: string = this.highlightColor;

  // ...
}
```

In HTML:
```html
<p [appBasicHighlight]="'yellow'"]>This will be highlighted!</p>
```

## Structural Directive

Again, we use the *ng* command to generate the required files:

``` bash
ng generate directive unless
```

Then our structural directive:

*src/app/basic-highlight.directive.ts*
```ts
import { Directive, ViewContainerRef, Input, TemplateRef } from '@angular/core';

@Directive({
  selector: '[appUnless]'
})
export class UnlessDirective {

  @Input('appUnless') set unless(condition: boolean) {
    if (!condition) {
      this.vcRef.createEmbeddedView(this.templateRef);
    } else {
      this.vcRef.clear();
    }
  }

  constructor(private templateRef: TemplateRef<any>, private vcRef: ViewContainerRef) { }

}
```

Here's how to use it in HTML:

*in any html*
```html
<div *appUnless="myCondition">
  <p>It worked!</p>
</div>
```

# Services

Services provide functionality shared across components, typically for data access or utility tasks.

Let's create a logging service. First, use the *ng* command:

``` bash
ng generate service logging
```

This command will generate our service:

*src/main/app/logging.service.ts*
```ts
import { Injectable } from '@angular/core';

@Injectable({
  providedIn: 'root' // tells the scope of the service: root (Singleton) or any concrete component.
})
export class LoggingService {

  debug(msg: string) {
    console.log('My Service: ' + msg);
  }
}
```

The *@Injectable* decorator makes our service available for dependency injection in components:

*any component.ts*
```ts
import { Component } from '@angular/core';

import { LoggingService } from '../logging.service';

@Component(
  // ..
)
export class MyComponent {
  constructor(private loggingService: LoggingService) {
  }

  aMethod() {
    loggingService.debug('My Message!');
  }
}
```

# Routing

Most sites consist of multiple pages or nested pages. Routing lets us navigate between them. Here's how to configure routing in Angular:

*src/app/app.module.ts*
```ts
// ...
import { Routes, RouterModule } from '@angular/router';

// Routes mapping
const appRoutes: Routes = [
  { path: '', component: PostListComponent },// static
  { path: 'posts', component: PostListComponent, children: [
    { path: ':id', component: PostComponent } // nested & dynamic
  ] }, 
  { path: 'about', component: AboutsComponent } // static
];

@NgModule({
  declarations: [
    AppComponent,
    PostListComponent,
    AboutComponent
  ],
  imports: [
    // ...
    RouterModule.forRoot(appRoutes) // We use RouterModule to register our routing
  ],
  providers: [],
  bootstrap: [AppComponent]
})
export class AppModule { }
```

Add a special *router-outlet* placeholder to the main *AppComponent* template. For nested routes, add an outlet to the components that render those routes as well:

*src/app/app.component.html*
```html
<app-header></app-header>
<div class="container">
    <div class="row">
        <div class="col-md-12">
            <router-outlet></router-outlet> <!-- Router placeholder -->
        </div>
    </div>
</div>
```

Angular replaces the *router-outlet* placeholder with the view of the corresponding component.

To add a navigation bar, we can do this:

*src/app/header/header.component.html*
```html
<ul class="nav navbar-nav">
  <li><a href="/posts">Noticias</a></li>
  <li><a href="/about">Sobre Nosotros</a></li>
</ul>
```

This reloads the browser to render the new page. To navigate without reloading, Angular provides the *routerLink* property binding:

*src/app/header/header.component.html*
```html
<ul class="nav navbar-nav">
  <!-- ... -->
  <li>
    <a [routerLink]="['/posts',1]" 
      [queryParams]="{key:'value'}">
      Go to Post with ID = 1
    </a>
  </li>
</ul>
```

Note that we're using absolute paths, which start with `/`. Without the leading slash, navigation is relative to the current path.

*routerLink* can navigate to absolute or relative paths, while *queryParams* appends optional parameters to the URL.

How can we navigate programmatically? Let's see an example:

*any component.ts*
```ts
// ...
import { Routes, ActivatedRoute } from '@angular/router';

@Component({
  // ...
})
export class MyComponent {

  constructor(private router: Router, // this is the service
    private route: ActivatedRoute) // this is to know in what route we're
  {  }

  navigateToAbout() {
    this.router.navigate(['/about']); // absolute path
  }

  navigateToPost(postId) {
    this.router.navigate(['post', postId], 
      { relativeTo: this.route,
      queryParams: { key : 'value' }
    }); // relative path
  }
}
```

Let's see how we can get path params and query values:

*src/app/post-list/post/post.component.ts*
```ts
// ...
import { Routes, ActivatedRoute } from '@angular/router';

@Component({
  // ...
})
export class PostComponent implements OnInit {
  postId : String;

  constructor(private route: ActivatedRoute) {  }

  ngOnInit() {
    this.postId = this.route.snapshot.params['id']; // this is how we get path params
    this.other = this.route.snapshot.queryParams['key'];

    this.route.params.subscribe((params: Param) => { this.postId = params['id'] }); // Reactive approach 
    this.route.queryParams.subscribe((params: Param) => { this.postId = params['id'] }); // Reactive approach 
  }
}
```

**- Manipulate the DOM depending on the current path:**

There are a bunch of options to enable/disable or manipulate the DOM depending on the current path. Refer to [the Angular documentation](https://codecraft.tv/courses/angular/routing/navigation/#_routerlinkactive) for more details.

**- How to preserve our query params among different paths:**

*any component.ts*
```ts
// ...

@Component({
  // ...
})
export class MyComponent {

  // ..

  navigateToEdit() {
    this.router.navigate(['edit'], 
      { queryParamsHandling: "merge" } // keep query params!
    }); 
  }
}
```

**- Redirect to:**

How can we redirect to another route based on a path match? In the route configuration:

*src/app/app.module.ts*
```ts
// ...
import { Routes, RouterModule } from '@angular/router';

// Routes mapping
const appRoutes: Routes = [
  { path: '', component: PostListComponent },
  { path: 'about', component: AboutsComponent },
  { path: '**', redirectTo: '/not-found', pathMatch: 'full', data: { message: 'Page Not Found' } } 
];

@NgModule({
  // ...
})
export class AppModule { }
```

**Order is important!** If we move the "not found" rule to the first place, it will navigate to the "not found" page always because the rule always applies.

Note that we pass static data (`message`) to our "not-found" view through the *data* field. For dynamic data, we can use the *resolve* field and a service.

**- How can we protect our paths:**

We can protect routes by implementing the *CanActivate* interface in a service and referencing it with the *canActivate* field in the route configuration. For nested routes, use the *CanActivateChild* interface. See the [documentation](https://angular.io/api/router/CanActivate) for more information.

# Custom Module

Let's move the routing rules into a separate module. Create an *AppRoutingModule*:

*src/app/app-routing.module.ts*
```ts
import { NgModule } from '@angular/core';

import { Routes, RouterModule } from '@angular/router';
// ...

const appRoutes: Routes = [
  { path: '', component: PostListComponent },
  { path: 'posts', component: PostListComponent },
  { path: 'about', component: AboutsComponent }
];

@NgModule({
  imports: [
    RouterModule.forRoot(appRoutes)
  ],
  exports: [ RouterModule ] // Anything we want to export
})
export class AppRoutingModule { }
```

Then import the custom module:

*src/app/app.module.ts*
```ts
// ...
import { AppRoutingModule } from './app-routing.module';

@NgModule({
  declarations: [
    // ...
  ],
  imports: [
    // ...
    AppRoutingModule // Import our custom module
  ],
  providers: [],
  bootstrap: [AppComponent]
})
export class AppModule { }
```

# Forms

Forms are the standard way to send user input to servers. Angular supports two approaches: template-driven and reactive forms.

## Template Driven

To use these features, import the *FormsModule*:

*src/app/app.module.ts*
```ts
// ...
import { FormsModule } from '@angular/forms'; 

@NgModule({
  // ...
  imports: [
  	// ...
	  FormsModule 
  ],
  // ...
})
export class AppModule { }
```

The template drives the form data through the *ngModel* binding and the *ngSubmit* event:

*any.component.html*
```html
<form (ngSubmit)="onSubmit(f)" #f="ngForm">
  <div>
    <label for="username">Username</label>
    <input type="text" id="username" ngModel name="user"/>
  </div>

  <div>
    <label for="email">Username</label>
    <input type="email" id="email" ngModel name="email"/>
  </div>

  <button type="submit">Submit</button>
</form>
```

*any.component.ts*
```ts
// ..
@Component(
  // ... 
)
export class AnyComponent {
  onSubmit(form: NgForm) {
    console.log(form);

    form.reset(); // this will clear the form data.
  }
}
```

We usually want to validate data before submitting it to the server. See the [Angular form validation guide](https://angular.io/guide/form-validation) and the list of [available validators](https://angular.io/api/forms/Validators).

## Reactive Approach

The reactive approach creates a form programmatically. Instead of *FormsModule*, we use *ReactiveFormsModule*:

*src/app/app.module.ts*
```ts
// ...
import { ReactiveFormsModule } from '@angular/forms'; 

@NgModule({
  // ...
  imports: [
  	// ...
	  ReactiveFormsModule 
  ],
  // ...
})
export class AppModule { }
```

*any.component.ts*
```ts
import { FormGroup, FormControl } from '@angular/forms';

// ..
@Component(
  // ... 
)
export class AnyComponent implements OnInit {

  form: FormGroup;

  ngOnInit() {
    this.form = new FormGroup({
      'user': new FormControl(null),
      'email': new FormControl(null)
    });
  }

  onSubmit() {
    console.log(form);

    form.reset(); // this will clear the form data.
  }
}
```

*any.component.html*
```html
<form (ngSubmit)="onSubmit()" [formGroup]="form">
  <div>
    <label for="username">Username</label>
    <input type="text" id="username" formControlName="user"/>
  </div>

  <div>
    <label for="email">Username</label>
    <input type="email" id="email" formControlName="email"/>
  </div>

  <button type="submit">Submit</button>
</form>
```

# Observables

Angular uses Observables throughout its framework. To learn more about the concept, see [the documentation](https://angular.io/guide/observables). Angular uses the [RxJS framework](https://rxjs-dev.firebaseapp.com/). For example, in `package.json`:

```json
{
  "name": "my-first-app",
  "version": "0.0.0",
  "scripts": {
    // ...
  },
  "private": true,
  "dependencies": {
    // ...
    "rxjs": "~6.3.3" // RxJS library
  },
  "devDependencies": {
    // ...
  }
}
```

Let's write a custom Observable that emits a couple of numbers and then fails:

*any component.ts*
```ts

import { Observable } from 'rxjs/Observable';
import 'rxjs/Rx';
import { Observer } from 'rxjs/Observer';
import { Subscription } from 'rxjs/Subscription';

// ...
export MyComponent implements OnInit, OnDestroy {

  susbcription: Subscription;

  constructor() {}

  ngOnInit() {
    const myNumbers = Observable.create((observer: Observer<number>) => {
      
      setTimeout(() => {
        observer.next(1);
      }, 1000);

      setTimeout(() => {
        observer.next(2);
      }, 1000);

      setTimeout(() => {
        observer.error('something failed!');
      }, 5000);
    })); 

    this.susbcription = myNumbers.subscribe(
      // handler
      (number: Number) => {
        console.log(number);
      },
      // errors: invoked when observer.error('something failed!'):
      (error: srting) => {
        console.log(error);
      },
      // completed: invoked when observer.complete();
      () => {
        console.log('completed!');
      }
    );
  }

  ngOnDestroy() {
    this.susbcription.unsubscribe();
  }
}
```

**It's important to unsubscribe when the component is destroyed.** Observables are streams, similar to Java streams, that let us transform or merge data. See the [RxJS Observable documentation](http://reactivex.io/rxjs/class/es6/Observable.js~Observable.html) to learn more.

# HttpClient

Angular 6 introduced the [HttpClient](https://angular.io/guide/http), replacing the older HTTP APIs.

We need to enable it in our module:

*src/app/app.module.ts*
```ts
// ...
import { BrowserModule }    from '@angular/platform-browser';
import { HttpClientModule } from '@angular/common/http';

@NgModule({
  // ...
  imports: [
  	// ...
    BrowserModule,
    HttpClientModule // after BrowserModule!
  ],
  // ...
})
export class AppModule { }
```

Create a service with the shared HTTP configuration:

src/app/config.data.service.ts*
```ts
import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';

@Injectable()
export class ConfigDataService {
  constructor(private http: HttpClient) { }
}
```

The *http* field exposes HTTP methods such as `get`, `post`, and `put`. These methods return an [Observable](https://angular.io/guide/observables), which we can subscribe to or transform with RxJS.

# Conclusion

What a long post! I enjoyed learning the basics of Angular, and there are still many topics I haven't covered. Angular has excellent documentation and community support; it's hard to imagine a question that hasn't already been answered on Stack Overflow. Choosing between React and Angular depends on your needs. Personally, I prefer to separate views from logic, even if that means giving up some reactivity. That's just my opinion!

See [my GitHub repository](https://github.com/Sgitario/angular-getting-started) for a complete example.
