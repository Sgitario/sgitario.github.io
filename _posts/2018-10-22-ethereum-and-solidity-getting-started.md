---
layout: post
title: Ethereum And Solidity Getting Started
date: 2018-10-22
tags: [ Blockchain ]
---

Ethereum networks consist of nodes that validate transactions and maintain the [blockchain](https://anders.com/blockchain/). Transactions can deploy or interact with smart contracts. Each operation has a cost measured in gas, which is paid in ether (or a denomination such as wei). The total cost depends on the operations a smart contract performs.

# Installation

To explore Ethereum networks, we can use [MetaMask](https://chrome.google.com/webstore/search/metamask). It is a browser extension intended for end users, not for development.

To deploy contracts and interact with them on Ethereum networks, we can use [web3.js](https://github.com/ethereum/web3.js/).

To write and compile custom smart contracts, we can use [Solidity](https://solidity.readthedocs.io/en/v0.4.25/).

## Metamask

- Install MetaMask [in Chrome](https://chrome.google.com/webstore/search/metamask).
- Accept terms and create an account. **Save the secret phrase or mnemonic account in a safe place.**
- Choose the correct network. Transactions on the "Main Ethereum" network cost real money, so we'll use the "Rinkeby Test Network" for testing.

A seed phrase is a mnemonic used to derive one or more accounts. Each account can hold a separate balance and be used for different purposes.

### How to receive Ether

Visit [Rinkeby Faucet](http://rinkeby-faucet.com) and enter the address shown next to My Account in the MetaMask extension:

![Get Ethers for Testing]({{ site.url }}{{ site.baseurl }}/images/ethereum_rinkeby_getting_ethers.png)

**For testing, sometimes you'll need much more money. If so, go to [faucet.rinkeby](http://faucet.rinkeby.io).**

**- What happened in between?**

1. Click **Submit** on the form.
2. The address is sent to the backend server.
3. The backend uses web3.js to create a transaction object.
4. The backend submits the transaction to the Rinkeby test network.
5. The backend waits for confirmation. The transaction reaches a node, which groups it with other pending transactions into a block and starts validating (or mining) it.
6. The backend sends a success message back to the browser.

**- What is a transaction?**

| Field  | Description |
| ------------- | ------------- |
| nonce | How many times the sender has sent a transaction |
| to | Address of the account receiving the funds |
| value | Amount of ether to send to the target address |
| gasPrice | Amount of ether the sender is willing to pay per unit of gas to process the transaction |
| startGas/gasLimit | Units of gas the transaction can consume |
| v / r / s | Cryptographic values used to generate the sender's account address, derived from the sender's private key |

Why do we need ether? Why are transactions so complex? We haven't covered another key concept: smart contracts.

## Smart Contracts

A smart contract is code deployed to the blockchain. Deploying a contract is itself a transaction.

### Solidity Programming Language

Smart contracts are written in the [Solidity programming language](https://solidity.readthedocs.io/en/v0.4.25/).

We can experiment with smart contracts using [this online editor](http://remix.ethereum.org).

Let's write this contract:

``` sol
pragma solidity^0.4.17;

contract Inbox {
    address public owner;
    string public message;

    constructor(string initialMessage) public {
        owner = msg.sender;
        message = initialMessage;
    }
    
    function setMessage(string newMessage) public {
        message = newMessage;
    }
}
```

**- Storage vs Memory**

The *storage* keyword makes a variable refer directly to the input variable, similar to using a reference in an object-oriented language.

``` sol
contract Numbers{
    int[] public numbers;

    function Numbers() public {
        numbers.push(1);
        numbers.push(2);

        int[] storage other = numbers; // numbers is the input of other field.
        other[0] = 3;
    }
}
```

The output for `numbers` and `other` is the same—`[3, 4]`—because they refer to the same storage location.

On the other hand, the *memory* keyword creates a copy of the input variable at a different memory location:

``` sol
contract Numbers{
    int[] public numbers;

    function Numbers() public {
        numbers.push(1);
        numbers.push(2);

        int[] memory other = numbers; // numbers is the input of other field.
        other[0] = 3;
    }
}
```

Now, `other` contains `[3, 2]`, while `numbers` contains `[1, 2]`.

The *memory* keyword is equivalent to:

``` sol
contract Numbers{
    int[] public numbers;

    function Numbers() public {
        numbers.push(1);
        numbers.push(2);

        changeArray(numbers);
    }

    function changeArray(int[] other) private {
        other[0] = 3;
    }
}
```

However, we can change this behavior by using the *storage* keyword:

``` sol
contract Numbers{
    int[] public numbers;

    function Numbers() public {
        numbers.push(1);
        numbers.push(2);

        changeArray(numbers);
    }

    function changeArray(int[] storage other) private {
        other[0] = 3;
    }
}
```

**- Types**

| Type  | Description |
| ------------- | ------------- |
| string  |   |
| bool  |   |
| int or int256 | Positive or negative whole numbers. We can specify the width with types such as `int8`, `int16`, or `int32`. |
| uint | Non-negative whole numbers |
| fixed | Decimal numbers |
| address | For example, `0x01ab1212...` for an account or client |
| fixed array | `int[3]` → `[1, 2, 3]` |
| dynamic array | `int[]` → `[1, 2, 3]` |

**- Mapping Type**

A mapping is like a key-value collection:

``` sol
contract MyContract {
    mapping(address => bool) public members;
    
    function addMember() public payable {
        require(msg.value > 0);
        members[msg.sender] = true;
    }

    function isActive() public {
        require(members[msg.sender]);
    }
}
```
**- Struct: Custom Type**

``` sol
contract MyContract {
    struct MyType {
        string name;
        bool flag;
    }

    MyType public instance;
    
    function method(string name, bool flag) public payable {
        MyType memory myType = MyType({
            name: name,
            flag: flag
        });

        instance = myType;
    }
}
```

**- Message Global Context**

Each message contains information about the sender and the transaction. We can access the sender's account from a smart contract like this:

| Field  | Description |
| ------------- | ------------- |
| msg.data | |
| msg.gas | amount of gas the current function invocation has available |
| msg.sender | sender account address |
| msg.value | amount of ether (in wei) that was sent along with the function invocation |

The `msg` instance is available in a smart contract constructor without any additional setup.

**- Payable Function Type**

Mark a public method as `payable` and use `require` to validate the transaction, for example:

``` sol
pragma solidity^0.4.17;

contract Inbox {
    ...

    function doSomethingThatRequiresMoney() public payable {
        require(msg.value > .01 ether, "Must have at least 0.01 ether");
        // ..
    }
}
```

**- How to send money to an address**

The contract's current balance is available through `this.balance`:

``` sol
contract Lottery {
    address public manager;

    // ...
    
    function sendMoneyToManager() public {
        manager.transfer(this.balance);
    }
}
```

**- Modifiers**

Modifiers help reduce duplication in smart contracts:

``` js
function fnc1() public mymodifier {
    // ...
}

function fnc2() public mymodifier {
    // ... 
}

modified mymodifier() {
    // do the common bits and then:
    _;
}
```

**- Other functions**

| Function  | Description |
| ------------- | ------------- |
| now | Current time |
| block.difficulty | A value used to resolve the current block |
| random | Example: |

``` js
function random() private view returns (uint) {
    return uint(keccak256(block.difficulty, now, an_array));
}
```

### What about the cost of a transaction?

If we update our smart contract to include a function like this:

``` sol
pragma solidity^0.4.17;

contract Inbox {
    ...
    
    function doMath(int a, int b) {
        a + b // ADD: Costs 3 gas
        a - b // SUB: Costs 3 gas
        a * b // MULTIPLY: Costs 5 gas
        a == b // EQ: Costs 3 gas
    }
}
```

We can use [this spreadsheet](https://docs.google.com/spreadsheets/d/1n6mRqkBz3iWcOlRem_mO09GtSKEKrAsfO7Frgx18pNU/edit#gid=0) to estimate the gas cost of our contract based on its operations and stored data. If we set a transaction's gas limit to 10 units, the operation above may not complete.

### How Do We Deploy Smart Contracts? 

Earlier, we said we'd use the Rinkeby test network. How do we deploy our smart contract to it? Let's introduce Truffle, since Remix runs only in the browser.

- **Compiler:** We need to connect our JavaScript project to the Solidity compiler.
- **Testing:** We need the Mocha test runner and Ganache/TestRPC (a local test network). We'll also use web3 to access our contract on the local network.
- **Deployment:** We need a deployment script and will use Infura as the provider.

``` plain
Project Structure:
    inbox ->
        contracts ->
            inbox.sol
        test ->
            inbox.test.js
        package.json
        compile.js
        deploy.js
```

Steps:
**- Installation**

```bash
npm init
npm install --save solc fs-extra
```

**- Write compile.js**

```js
const path = require('path'); // for cross platform 
const fs = require('fs-extra');
const solc = require('solc');

const buildPath = path.resolve(__dirname, 'build');

// Remove build
fs.removeSync(buildPath);

// Create build folder if it does not exist
fs.ensureDirSync(buildPath);

const inboxPath = path.resolve(__dirname, 'contracts', 'inbox.sol');
let source = fs.readFileSync(inboxPath, 'utf8');
let output = solc.compile(source, 1).contracts;

// Copy contracts inside the .sol file into the build folder
for (let contract in output) {
    fs.outputJsonSync(
        path.resolve(buildPath, contract.replace(':', '') + '.json'), 
        output[contract]
    );
}
```

**- Run compile**

```bash
node compile.js
```

**- Prepare for testing**

```bash
npm install --save mocha ganache-cli web3@1.0.0-beta.26
```

**- Write test/inbox.test.js**

```js
const assert = require('assert');
const ganache = require('ganache-cli');
const Web3 = require('web3');

const provider = ganache.provider();
const web3 = new Web3(provider);

const Inbox = require('../build/Inbox.json');

let accounts;
let inbox;

beforeEach(async () => {
    // Get a list of all accounts
    accounts = await web3.eth.getAccounts();

    // Use one of those accounts to deploy the contract
    inbox = await new web3.eth.Contract(JSON.parse(Inbox.interface))
        .deploy({ data: Inbox.bytecode, arguments: [ 'Hello world!'] })
        .send({ from: accounts[0], gas: '1000000' });

    inbox.setProvider(provider)
});

describe('Inbox', () => {
    it ('deploys a contract', () => {
        // To operate with the contract, we need the address:
        assert.ok(inbox.options.address);
    });
    it('has a default message', async () => {
        const message = await inbox.methods.message().call();
        assert.equal(message, 'Hello world!');
    });
    it('can change the message', async () => {
        await inbox.methods.setMessage('This is a new message').send({ from: accounts[0], gas: '1000000' });
        const message = await inbox.methods.message().call();
        assert.equal(message, 'This is a new message'); 
    });
});
```

Update `package.json` to use Mocha as the test runner:

```json
"scripts": {
    "test": "mocha"
  },
```

Run the tests with `npm run test`.

**- Preparing For Deployment**

We want to prevent anyone from modifying the contract code. One solution is to create another contract that acts as a factory:

``` sol
pragma solidity^0.4.17;

contract InboxFactory {
    address[] public deployedInbox;

    function createInbox(string initialMessage) public {
        address newInbox = new Inbox(initialMessage); // send msg.sender if our contract wans the original sender
        deployedInbox.push(newInbox);
    }

    function getDeployedInbox() public view returns (address[]) {
        return deployedInbox;
    }
}

contract Inbox {
    // ...
}
```

**- Write deployment script**

We'll use Infura and the account we created in MetaMask. Infura provides access to a node on the target Ethereum network and makes it easier to submit contract transactions.

- Sign up for Infura at https://infura.io/.
- Create a project (for example, "Rinkeby API") and select the Rinkeby network.
- Install the Truffle module (the provider).

```bash
npm install --save truffle-hdwallet-provider
```

- Write the deploy.js file:

```js
const HDWalletProvider = require('truffle-hdwallet-provider');
const Web3 = require('web3');
const Inbox = require('build/Inbox.json');

const provider = new HDWalletProvider(
    'inhale require dry moment bubble deposit seed embark flock opinion fragile just', // mnemonic account
    'https://rinkeby.infura.io/v3/58f26bf5af6a4a97b6d5daa81b044266'
);

const web3 = new Web3(provider);

const deploy = async () => {
    const accounts = await web3.eth.getAccounts();

    console.log('Attempting to deploy from account', accounts[0]); // we'll use the first account we have in the mnemonic account.

    const result = await new web3.eth.Contract(JSON.parse(Inbox.interface))
        .deploy({ data: '0x' + Inbox.bytecode, arguments: [ 'Hello world!'] })
        .send({ gas: '1000000', from: accounts[0] });

    console.log('Contract interface: ' + interface);
    console.log('Contract deployed to', result.options.address); // we need the address to work with this contract!
};

deploy();
```

Output:

``` sol
Attempting to deploy from account 0xA94044008e2C5E01A473571FBd95A357f47557bC
Contract interface: [{"constant":true,"inputs":[],"name":"manager","outputs":[{"name":"","type":"address"}],"payable":false,"stateMutability":"view","type":"function"},{"constant":false,"inputs":[],"name":"pickWinner","outputs":[],"payable":false,"stateMutability":"nonpayable","type":"function"},{"constant":true,"inputs":[],"name":"getPlayers","outputs":[{"name":"","type":"address[]"}],"payable":false,"stateMutability":"view","type":"function"},{"constant":false,"inputs":[],"name":"enter","outputs":[],"payable":true,"stateMutability":"payable","type":"function"},{"constant":true,"inputs":[{"name":"","type":"uint256"}],"name":"players","outputs":[{"name":"","type":"address"}],"payable":false,"stateMutability":"view","type":"function"},{"inputs":[],"payable":false,"stateMutability":"nonpayable","type":"constructor"}]
Contract deployed to 0xF9b1a29BCc53517247cc35790b130f90C44431cF
```

**Copy the contract address "0xdAf3aA08075E5eed4b323B87EA976B7DA27f0beC". And also the interface. We'll be using it later in this tutorial!**

- Check your contract on [Rinkeby Etherscan](https://rinkeby.etherscan.io) by searching for its address. For the main network, use [Etherscan](https://etherscan.io).
- We can also use Remix to test the deployed contract; we only need its address.

# Frontend Development

We'll use React for the frontend; it integrates easily with web3 and MetaMask.

**- Install react in our project and create the react project**

``` bash
npm install -g create-react-app
create-react-app inbox-react
cd inbox-react
npm start
```

The UI will be available at `localhost:3000`.

**- Install dependencies to connect with Ethereum**

``` bash
npm install --save web3@1.0.0-beta.35
```

**- Configure web3**

Web3 provides access to an Ethereum network, such as Rinkeby or mainnet.

**We'll assume users have MetaMask installed.** MetaMask injects a web3 provider into the page, and we cannot prevent it. Therefore, we'll use the web3 version we installed earlier and connect it to MetaMask's provider.

Let's create a new library in src/web3.js:

```js
import Web3 from 'web3';

const web3 = new Web3(window.web3.currentProvider); // use provider from Metamask extension;

export default web3;
```

And import this library in src/App.js:

```js
import React, { Component } from 'react';
import logo from './logo.svg';
import './App.css';
import web3 from './web3';

class App extends Component {
  render() {
    console.log(web3.version);
    web3.eth.getAccounts().then(console.log)

    // ...
  }
}

export default App;
```

**- Use the inbox contract**

We'll use the same contract as before. Run `node deploy.js` to get its interface and address again.

Create a new library, `src/inbox.js`.
```js
import web3 from './web3';

// contract address
const address = '0xF9b1a29BCc53517247cc35790b130f90C44431cF';
// contract interface: abi
const abi = [{"constant":true,"inputs":[],"name":"manager","outputs":[{"name":"","type":"address"}],"payable":false,"stateMutability":"view","type":"function"},{"constant":false,"inputs":[],"name":"pickWinner","outputs":[],"payable":false,"stateMutability":"nonpayable","type":"function"},{"constant":true,"inputs":[],"name":"getPlayers","outputs":[{"name":"","type":"address[]"}],"payable":false,"stateMutability":"view","type":"function"},{"constant":false,"inputs":[],"name":"enter","outputs":[],"payable":true,"stateMutability":"payable","type":"function"},{"constant":true,"inputs":[{"name":"","type":"uint256"}],"name":"players","outputs":[{"name":"","type":"address"}],"payable":false,"stateMutability":"view","type":"function"},{"inputs":[],"payable":false,"stateMutability":"nonpayable","type":"constructor"}];

export default new web3.eth.Contract(abi, address);
```

Then import the library into `src/App.js`:

```js
import React, { Component } from 'react';
import logo from './logo.svg';
import './App.css';
import web3 from './web3';
import inbox from './inbox';

class App extends Component {
  state = {
    owner: '',
    balance: ''
  };

  async componentDidMount() {
    const owner = await inbox.methods.owner().call();
    const balance = await web3.eth.getBalance(inbox.options.address); // get the money inside of the contract
    this.setState( { owner, balance });
  }

  render() {
    
    console.log(web3.version);
    // See accounts in Metamask
    web3.eth.getAccounts().then(console.log);

    return (
      <div>
        <h2>Inbox Contract</h2>
        <p>This contract is owner by {this.state.owner}.
        The balance in the contract is {web3.utils.fromWei(this.state.balance, 'ether')} ether!</p>
      </div>
    );
  }
}

export default App;
```

**- Let's update the contract from UI:**

```js
// ..

class App extends Component {
  state = {
    owner: '',
    balance: '',
    message: ''
  };

  // ..

  onSubmit = async (event) => {
    event.preventDefault(); // Stop the event in the html tree.

    const accounts = await web3.eth.getAccounts();
    await inbox.methods.setMessage(this.state.message).send({
      from: accounts[0],
      gas: '1000000' 
    });
  };

  render() {
    
    // ..

    return (
      <div>
        <h2>Inbox Contract</h2>
        <p>
            This contract is owner by {this.state.owner}.
            The balance in the contract is {web3.utils.fromWei(this.state.balance, 'ether')} ether!
        </p>

        <h2>Message: {this.state.message}</h2>

        <hr />

        <form onSubmit={this.onSubmit}>
          <h4>Want to change the message?</h4>
          <div>
            <label>Type the new message</label>
            <input value={this.state.message}
              onChange={event => this.setState({ message: event.target.value })}>
            </input>
          </div>

          <button>Enter</button>
        </form>
      </div>
    );
  }
}
```

If your contract has a payable function, pass a `value` field to the `send` method:

```js
onSubmit = async (event) => {
    // ..
    await inbox.methods.setMessage(this.state.message).send({
      from: accounts[0],
      value: web3.utils.toWei(this.state.value, 'ether')
    });
  };
```

# Source Code

See [my GitHub repository](https://github.com/Sgitario/blockchain-full-guide) for a complete example.
